# Hospital Management System

A Python mini-application that processes, stores and manipulates hospital data using
**SQLite**, **pandas DataFrames**, **CSV/JSON files**, a **public API**, **logging** and **Git**.

Group project for **Advanced Programming (DTSC2207)**, Fall 2026/2027.

## Project Description

_To be completed: what the system does, the dataset used and how the data flows through the program._

## Team and Task Distribution

| Member | Parts | Branch |
|--------|-------|--------|
| _Member 1_ | A: Git workflow, B: SQLite database design, C: Python–SQLite connection, D: CSV export/import | `feature/database` |
| _Member 2_ | E: API integration, F: Debugging, G: Logging | `feature/API`, `feature/logging` |

## Project Structure

_To be completed as files are added._

## Requirements

- Python 3.10+
- Packages listed in `requirements.txt`

## How to Run

```bash
pip install -r requirements.txt
python main.py
```

_To be updated once the entry point is finalised._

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

## Screenshots

_Screenshots of commits, branches and merged pull requests go here._
