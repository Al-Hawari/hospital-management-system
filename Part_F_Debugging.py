"""
Part F - Debugging demo.

Run with:  python Part_F_Debugging.py

We planted three bugs on purpose. For each one this script:
  1. runs the buggy version and lets logging catch the problem
  2. runs the fixed version to show it now works

It uses a temporary in-memory database and a small sample that has the
same shape as the DummyJSON response, so it works the same every time,
even without internet. The full write-up is in Part_F_DebuggingReport.md.
"""

import logging
import sqlite3

from Part_G_Logging import setup_logging
from Part_B_Database import create_tables

logger = logging.getLogger("Part_F_Debugging")

# A tiny copy of what https://dummyjson.com/users sends back
SAMPLE_API_RESPONSE = {
    "users": [
        {"id": 1, "firstName": "Sara", "lastName": "Ali", "age": 34, "height": 162.5,
         "weight": 58.0, "bloodGroup": "A+", "address": {"city": "Muscat"}},
        {"id": 2, "firstName": "Omar", "lastName": "Khan", "age": 51, "height": 178.0,
         "weight": 84.2, "bloodGroup": "O-", "address": {"city": "Sohar"}},
    ],
    "total": 2,
    "skip": 0,
    "limit": 2,
}


def fresh_database():
    """Make a new empty database in memory, with foreign keys switched on."""
    conn = sqlite3.connect(":memory:")
    conn.execute("PRAGMA foreign_keys = ON")
    create_tables(conn)
    return conn


# ---------------------------------------------------------------- Bug 1
def buggy_get_names(data):
    # BUG 1: loops over the response as if it were a plain list (the way
    # JSONPlaceholder sends it). DummyJSON sends a dict, so the loop gets
    # the keys "users", "total"... and "users"["firstName"] fails.
    return [user["firstName"] for user in data]


def fixed_get_names(data):
    # FIX: the list of users is inside the "users" key
    return [user["firstName"] for user in data["users"]]


# ---------------------------------------------------------------- Bug 2
def buggy_insert_patient(conn, user):
    # BUG 2: uses the API's field name "height" as the column name,
    # but the column in the patients table is called "height_cm"
    conn.execute(
        "INSERT INTO patients (patient_id, first_name, last_name, height) VALUES (?, ?, ?, ?)",
        (user["id"], user["firstName"], user["lastName"], user["height"]),
    )


def fixed_insert_patient(conn, user):
    # FIX: use the real column name from the table design
    conn.execute(
        "INSERT INTO patients (patient_id, first_name, last_name, height_cm) VALUES (?, ?, ?, ?)",
        (user["id"], user["firstName"], user["lastName"], user["height"]),
    )


# ---------------------------------------------------------------- Bug 3
def buggy_refresh_patient(conn, user):
    # BUG 3: INSERT OR REPLACE looks like a harmless "insert or update", but
    # it DELETES the old row and inserts a new one. Because appointments has
    # ON DELETE CASCADE, the delete also wipes that patient's appointments.
    # No error is raised, the data just disappears.
    conn.execute(
        "INSERT OR REPLACE INTO patients (patient_id, first_name, last_name, age) VALUES (?, ?, ?, ?)",
        (user["id"], user["firstName"], user["lastName"], user["age"]),
    )


def fixed_refresh_patient(conn, user):
    # FIX: ON CONFLICT ... DO UPDATE changes the existing row in place,
    # so nothing is deleted and the appointments stay
    conn.execute(
        """INSERT INTO patients (patient_id, first_name, last_name, age) VALUES (?, ?, ?, ?)
           ON CONFLICT (patient_id) DO UPDATE SET
               first_name = excluded.first_name,
               last_name  = excluded.last_name,
               age        = excluded.age""",
        (user["id"], user["firstName"], user["lastName"], user["age"]),
    )


def count_appointments(conn, patient_id):
    return conn.execute(
        "SELECT COUNT(*) FROM appointments WHERE patient_id = ?", (patient_id,)
    ).fetchone()[0]


def setup_patient_with_appointments(conn):
    """Patient 1 with two booked appointments, the starting point for Bug 3."""
    fixed_insert_patient(conn, SAMPLE_API_RESPONSE["users"][0])
    conn.executemany(
        "INSERT INTO appointments (patient_id, department, doctor, appointment_date, fee, status) "
        "VALUES (1, ?, ?, ?, ?, 'Scheduled')",
        [("Cardiology", "Dr. Layla Hassan", "2026-12-20", 50),
         ("Radiology", "Dr. Yousuf Said", "2026-12-22", 80)],
    )


def refresh_and_check(conn, refresh_function):
    """Refresh patient 1 and log how many appointments survived."""
    before = count_appointments(conn, 1)
    refresh_function(conn, SAMPLE_API_RESPONSE["users"][0])
    after = count_appointments(conn, 1)
    if after < before:
        # This check is how we spotted Bug 3: there was no error, only missing rows
        logger.warning("Patient 1 had %d appointments before the refresh and %d after!", before, after)
    else:
        logger.info("Patient 1 still has %d appointments after the refresh", after)


# ---------------------------------------------------------------- demo
def run_bug_1():
    logger.info("===== Bug 1: reading the API response =====")
    try:
        buggy_get_names(SAMPLE_API_RESPONSE)
    except TypeError:
        # logger.exception saves the whole traceback in the log file,
        # which shows the exact line that broke
        logger.exception("Bug 1 detected")
    logger.info("Fixed version returns: %s", fixed_get_names(SAMPLE_API_RESPONSE))


def run_bug_2():
    logger.info("===== Bug 2: wrong column name =====")
    conn = fresh_database()
    user = SAMPLE_API_RESPONSE["users"][1]
    try:
        buggy_insert_patient(conn, user)
    except sqlite3.OperationalError:
        logger.exception("Bug 2 detected")
    fixed_insert_patient(conn, user)
    row = conn.execute("SELECT first_name, height_cm FROM patients WHERE patient_id = 2").fetchone()
    logger.info("Fixed version stored: %s", row)
    conn.close()


def run_bug_3():
    logger.info("===== Bug 3: INSERT OR REPLACE deletes appointments =====")
    conn = fresh_database()
    setup_patient_with_appointments(conn)
    refresh_and_check(conn, buggy_refresh_patient)    # logs a WARNING: appointments gone
    conn.close()

    conn = fresh_database()
    setup_patient_with_appointments(conn)
    refresh_and_check(conn, fixed_refresh_patient)    # logs INFO: appointments kept
    conn.close()


if __name__ == "__main__":
    setup_logging()
    run_bug_1()
    run_bug_2()
    run_bug_3()
    logger.info("Debugging demo finished, see logs/hospital.log for the full tracebacks")
