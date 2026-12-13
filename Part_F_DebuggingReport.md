# Debugging Report: Hospital Management System

This report covers Part F of the project. We planted three bugs on purpose, found each one, fixed it and wrote down what happened. We also replaced `print()` with logging across the project.

You can rerun all three bugs with:

```
python Part_F_Debugging.py
```

The script runs each buggy version, then the fixed one. Messages appear in the terminal and are saved to `logs/hospital.log`, together with the full tracebacks.

## Summary

| # | Bug | Type | How we found it | Fix |
|---|-----|------|-----------------|-----|
| 1 | Looped over the API response as if it were a list | `TypeError` (crash) | Traceback in the log | Read the list from `data["users"]` |
| 2 | Used the API field name `height` as the column name | `sqlite3.OperationalError` (crash) | Error message names the missing column | Use the real column `height_cm` |
| 3 | Used `INSERT OR REPLACE` to refresh patients | Logic bug (no error, data lost) | Logged appointment counts before and after | Use `INSERT ... ON CONFLICT DO UPDATE` |

---

## Bug 1: Reading the API response the wrong way

**Where:** `buggy_get_names()` in `Part_F_Debugging.py` (the real code is `fetch_patients()` in `Part_E_ApiIntegration.py`)

**What we planted:**

```python
return [user["firstName"] for user in data]
```

We first tested with JSONPlaceholder, which sends a plain list of users. DummyJSON sends a dictionary instead, with the list inside a `"users"` key:

```json
{ "users": [ {...}, {...} ], "total": 208, "skip": 0, "limit": 100 }
```

**What happened:** looping over a dictionary gives you its keys, so `user` was the string `"users"`. Then `"users"["firstName"]` crashed:

```
ERROR | Part_F_Debugging | Bug 1 detected
Traceback (most recent call last):
  ...
TypeError: string indices must be integers, not 'str'
```

**How we found it:** the traceback pointed straight at the list comprehension. To check the cause we put a `breakpoint()` just before that line and ran `type(data)` and `data.keys()` in the debugger. That showed `dict` and `dict_keys(['users', 'total', 'skip', 'limit'])`.

**Fix:**

```python
return [user["firstName"] for user in data["users"]]
```

**Result:**

```
INFO | Part_F_Debugging | Fixed version returns: ['Sara', 'Omar']
```

In the real code, `fetch_patients()` also catches `KeyError`, so if the API ever changes its format again we get a clear log message instead of a crash.

---

## Bug 2: Wrong column name in the INSERT

**Where:** `buggy_insert_patient()` in `Part_F_Debugging.py` (the real code is `COLUMN_MAP` and `UPSERT_SQL` in `Part_E_ApiIntegration.py`)

**What we planted:**

```python
"INSERT INTO patients (patient_id, first_name, last_name, height) VALUES (?, ?, ?, ?)"
```

The API calls the field `height`, but the table design in `Part_B_Database.py` calls the column `height_cm`.

**What happened:**

```
ERROR | Part_F_Debugging | Bug 2 detected
Traceback (most recent call last):
  ...
sqlite3.OperationalError: table patients has no column named height
```

**How we found it:** the error message names the exact column it couldn't find. We compared it with the table design printed by `show_schema()`, which lists `height_cm` and not `height`.

**Fix:** use the real column name:

```python
"INSERT INTO patients (patient_id, first_name, last_name, height_cm) VALUES (?, ?, ?, ?)"
```

**Result:**

```
INFO | Part_F_Debugging | Fixed version stored: ('Omar', 178.0)
```

To stop this kind of mistake from coming back, the real code keeps every API-to-column match in one place, the `COLUMN_MAP` dictionary in `Part_E_ApiIntegration.py` (`"height": "height_cm"`, `"weight": "weight_kg"`, and so on).

---

## Bug 3: `INSERT OR REPLACE` silently deleted appointments

**Where:** `buggy_refresh_patient()` in `Part_F_Debugging.py` (the real code is `UPSERT_SQL` in `Part_E_ApiIntegration.py`)

**What we planted:**

```python
"INSERT OR REPLACE INTO patients (patient_id, first_name, last_name, age) VALUES (?, ?, ?, ?)"
```

The idea was to refresh a patient's details from the API: insert them if they're new, or update them if they already exist.

**What happened:** no error at all, which is what makes this bug dangerous. `INSERT OR REPLACE` doesn't update the existing row. It **deletes** it and inserts a new one. The `appointments` table has `ON DELETE CASCADE` on its foreign key, so deleting the patient also deleted all of their appointments.

**How we found it:** we logged the number of appointments before and after the refresh. The count dropped from 2 to 0:

```
WARNING | Part_F_Debugging | Patient 1 had 2 appointments before the refresh and 0 after!
```

Without that check we wouldn't have noticed until someone looked for a booking that had disappeared.

**Fix:** use an "upsert", which changes the existing row in place:

```python
"""INSERT INTO patients (patient_id, first_name, last_name, age) VALUES (?, ?, ?, ?)
   ON CONFLICT (patient_id) DO UPDATE SET
       first_name = excluded.first_name,
       last_name  = excluded.last_name,
       age        = excluded.age"""
```

`excluded` means "the values we just tried to insert".

**Result:**

```
INFO | Part_F_Debugging | Patient 1 still has 2 appointments after the refresh
```

In the full program, `store_patients()` logs how many rows were new and how many were updated (`Stored 100 patients from the API (98 new, 2 updated)`), and all appointments are still there afterwards.

---

## Replacing `print()` with logging

The original `Part_B_Database.py` used `print()` in `show_schema()` and `check_foreign_key()`. Printed messages disappear when the terminal closes, have no timestamp and no level, so you can't tell a normal message from a failure. We replaced them with logger calls.

**Before:**

```python
print(f"Appointment for non-existent patient 9999 rejected: {error}")
```

**After:**

```python
logger.error("Could not book appointment for patient 9999 (patient does not exist): %s", error)
```

Which now appears in `logs/hospital.log` as:

```
2026-12-09 13:34:00 | ERROR    | Part_B_Database       | Could not book appointment for patient 9999 (patient does not exist): FOREIGN KEY constraint failed
```

There are no `print()` calls left in the application code (`main.py` and the `Part_` modules). The only ones are in `prepare_data.py`, the one-off script that built the CSV files, which isn't part of the program that runs. Every module gets its own logger with `logging.getLogger(__name__)`, and `Part_G_Logging.py` sends everything to both the terminal and the log file.

## Tools and techniques we used

- **Tracebacks**: `logger.exception()` saves the full traceback to the log file, so we could see the exact failing line after the program finished.
- **The debugger**: we used `breakpoint()` (pdb) to stop just before the failing line and look at variables such as `type(data)`.
- **Logging checks**: logging row counts before and after an operation caught Bug 3, which raised no error.
- **Profiling**: `main.py` runs Parts B to D under `cProfile` and saves the slowest functions to `logs/profile_stats.txt`. Most of the time is spent on the network request and on writing the raw JSON file.
