# Hospital Management System

A Python mini-application that processes, stores and manipulates hospital data using
**SQLite**, **pandas DataFrames**, **CSV/JSON files**, a **public API**, **logging** and **Git**.

Group project for **Advanced Programming (DTSC2207)**, Fall 2026/2027.

## Project Description

The system manages **patients** and their **appointments**:

- **Patients** (208) come from the public [DummyJSON users API](https://dummyjson.com/users). Only
  hospital-relevant fields are kept (name, age, gender, birth date, blood group, height, weight,
  phone, email, city). DummyJSON's fake passwords, SSNs, bank cards and crypto wallets are dropped
  on purpose: a hospital system has no reason to store them.
- **Appointments** (500) are synthetic. DummyJSON has no medical data, so `prepare_data.py`
  generates them with a fixed random seed and links each one to a real patient ID. Each has a
  department, doctor, diagnosis, date, fee (OMR) and status (Completed / Scheduled / Cancelled).

`main.py` builds the SQLite database from the CSV files, then demonstrates inserting, updating
and deleting records, retrieving them into DataFrames and querying with logical operators. It
then refreshes the patients from the DummyJSON API and saves them as JSON, exports and imports
CSV data, and ends with a short logging demo. Everything is logged to the terminal and to
`logs/hospital.log`, and Parts B to D are profiled with `cProfile`.

## Team and Task Distribution

| Member | Parts | Branch |
|--------|-------|--------|
| _Member 1_ | A: Git workflow, B: SQLite database design, C: Python–SQLite connection, D: CSV export/import | `feature/database` |
| _Member 2_ | E: API integration, F: Debugging, G: Logging | `feature/API`, `feature/logging` |

## Project Structure

```
hospital-management-system/
├── main.py                     # Runs Parts B, C, E, D and the logging demo
├── Part_B_Database.py          # Part B: connection, table design (PK/FK), loading CSV data
├── Part_C_Crud.py              # Part C: insert / update / delete, DataFrames, logical-operator queries
├── Part_D_ExportImport.py      # Part D: export 3 attributes to CSV, import CSV into a DataFrame
├── Part_E_ApiIntegration.py    # Part E: fetch patients from DummyJSON, store them, write JSON
├── Part_F_Debugging.py         # Part F: three planted bugs, detected and fixed
├── Part_F_DebuggingReport.md   # Part F: write-up of each bug and the print -> logging change
├── Part_G_Logging.py           # Part G: logging to the terminal and logs/hospital.log
├── prepare_data.py             # One-time dataset preparation (DummyJSON + generated appointments)
├── hospital.db                 # SQLite database (created by main.py)
├── data/
│   ├── patients.csv            # 208 patients
│   ├── appointments.csv        # 500 appointments
│   └── api_raw_response.json   # Part E: raw API response
├── exports/
│   └── patient_blood_groups.csv   # Part D export
├── output/
│   └── patients_from_api.json  # Part E: JSON output
├── logs/
│   ├── hospital.log            # Part G: log file
│   └── profile_stats.txt       # cProfile results
├── docs/screenshots/           # Screenshots used below
├── GIT_SETUP.md                # Git commands used to set up and run the workflow
└── requirements.txt
```

## Database Design (Part B)

```
patients                          appointments
─────────────────────             ─────────────────────────
patient_id   PK  ◄──────────┐     appointment_id   PK
first_name                  └──── patient_id       FK → patients.patient_id
last_name                         department          (ON DELETE CASCADE)
age                               doctor
gender                            diagnosis
birth_date                        appointment_date
blood_group                       fee
height_cm, weight_kg              status
phone, email, city
```

One patient can have many appointments (one-to-many). Foreign keys are enforced with
`PRAGMA foreign_keys = ON`, so an appointment for a non-existent patient is rejected, and deleting
a patient removes their appointments automatically.

## Requirements

- Python 3.10+
- Packages listed in `requirements.txt`

## How to Run

```bash
pip install -r requirements.txt

python main.py            # run Parts B, C, E, D and the logging demo
python main.py --pause    # same, but waits for Enter after each section
python Part_F_Debugging.py   # Part F: the three planted bugs and their fixes
```

`main.py` rebuilds `hospital.db` from the CSV files on every run, then refreshes patients 1–100
from the DummyJSON API (this needs internet; without it, the error is logged and the saved copy
in `data/api_raw_response.json` is used instead). `prepare_data.py` only needs to run again to
re-download the patients from DummyJSON.

## Git Workflow

- `main`: stable code only; every change arrives through a pull request.
- `feature/database`: Parts B, C and D (SQLite design, CRUD, queries, CSV export/import).
- `feature/API`: Part E (public API, storing results in the database, JSON output).
- `feature/logging`: Parts F and G (debugging and logging).

Commit messages follow the Conventional Commits style:

- `feat:` a new feature
- `fix:` a bug fix
- `refactor:` restructuring code without changing behaviour
- `docs:` / `chore:` documentation and project housekeeping

See [GIT_SETUP.md](GIT_SETUP.md) for the exact commands used.

## Screenshots

_Screenshots are saved in `docs/screenshots/` and added here._

| Screenshot | Shows |
|------------|-------|
| [01-branches.png](docs/screenshots/01-branches.png) | All four branches on GitHub |
| [02-commits.png](docs/screenshots/02-commits.png) | Commit history from both team members with feat: / fix: / refactor: / docs: messages |
| [03a-pr1-database.png](docs/screenshots/03a-pr1-database.png) | Pull request #1 from feature/database into main |
| [03b-pr2-api.png](docs/screenshots/03b-pr2-api.png) | Pull request #2 from feature/API into main |
| [03c-pr3-logging.png](docs/screenshots/03c-pr3-logging.png) | Pull request #3 from feature/logging into main |
| [04a-merged-pr1.png](docs/screenshots/04a-merged-pr1.png) | Pull request #1 merged |
| [04b-merged-pr2.png](docs/screenshots/04b-merged-pr2.png) | Pull request #2 merged |
| [04c-merged-pr3.png](docs/screenshots/04c-merged-pr3.png) | Pull request #3 merged |
| [05a-part-b1-create-tables.png](docs/screenshots/05a-part-b1-create-tables.png) | Part B1: tables with primary and foreign keys |
| [05b-part-b2-load-data-fk-test.png](docs/screenshots/05b-part-b2-load-data-fk-test.png) | Part B2: CSV data loaded and the foreign key test |
| [06a-part-c1-insert.png](docs/screenshots/06a-part-c1-insert.png) | Part C1: insert a patient and an appointment |
| [06b-part-c2-update.png](docs/screenshots/06b-part-c2-update.png) | Part C2: update the status and phone |
| [06c-part-c3-delete-cascade.png](docs/screenshots/06c-part-c3-delete-cascade.png) | Part C3: delete, with ON DELETE CASCADE |
| [06d-part-c4-dataframes.png](docs/screenshots/06d-part-c4-dataframes.png) | Part C4: records retrieved into DataFrames |
| [06e-part-c5-query1.png](docs/screenshots/06e-part-c5-query1.png) | Part C5: query 1 (AND + OR) |
| [06f-part-c6-query2.png](docs/screenshots/06f-part-c6-query2.png) | Part C6: query 2 (AND + OR + NOT) |
| [07a-part-d1-export.png](docs/screenshots/07a-part-d1-export.png) | Part D1: three attributes exported to CSV |
| [07b-part-d2-import.png](docs/screenshots/07b-part-d2-import.png) | Part D2: CSV imported back into a DataFrame |
| [08-part-e-api.png](docs/screenshots/08-part-e-api.png) | Part E: patients fetched from the API, stored and saved as JSON |
| [09-part-f-debugging.png](docs/screenshots/09-part-f-debugging.png) | Part F: three planted bugs detected and fixed |
| [10-part-g-logging.png](docs/screenshots/10-part-g-logging.png) | Part G: INFO, WARNING and ERROR log messages |
| [11-pull-requests.png](docs/screenshots/11-pull-requests.png) | All three pull requests merged |

### Branches

![Branches](docs/screenshots/01-branches.png)

### Commits

![Commits](docs/screenshots/02-commits.png)
