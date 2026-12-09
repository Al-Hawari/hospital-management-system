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
and deleting records, retrieving them into DataFrames, querying with logical operators, and
exporting/importing CSV data.

## Team and Task Distribution

| Member | Parts | Branch |
|--------|-------|--------|
| _Member 1_ | A: Git workflow, B: SQLite database design, C: Python–SQLite connection, D: CSV export/import | `feature/database` |
| _Member 2_ | E: API integration, F: Debugging, G: Logging | `feature/API`, `feature/logging` |

## Project Structure

```
hospital-management-system/
├── main.py                 # Runs Parts B, C and D in order
├── database.py             # Part B: connection, table design (PK/FK), loading CSV data
├── crud.py                 # Part C: insert / update / delete, DataFrames, logical-operator queries
├── export_import.py        # Part D: export 3 attributes to CSV, import CSV into a DataFrame
├── prepare_data.py         # One-time dataset preparation (DummyJSON + generated appointments)
├── hospital.db             # SQLite database (created by main.py)
├── data/
│   ├── patients.csv        # 208 patients
│   └── appointments.csv    # 500 appointments
├── exports/
│   └── patient_blood_groups.csv   # Part D export
├── docs/screenshots/       # Screenshots used below
├── GIT_SETUP.md            # Git commands used to set up and run the workflow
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

python main.py            # run Parts B, C and D
python main.py --pause    # same, but waits for Enter after each section
```

`main.py` rebuilds `hospital.db` from the CSV files on every run, so the output is always the
same. `prepare_data.py` only needs to run again to re-download the patients from DummyJSON.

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
|---|---|
| `01-branches.png` | All four branches on GitHub |
| `02-commits.png` | Commit history with `feat:` / `refactor:` / `fix:` messages |
| `03-pull-request.png` | Pull request from `feature/database` into `main` |
| `04-merged.png` | The merged pull request |
| `05-part-b.png` | Table design and foreign key test |
| `06-part-c.png` | Insert, update, delete and the two queries |
| `07-part-d.png` | CSV export and import |
