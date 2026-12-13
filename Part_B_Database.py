"""
Part B - SQLite database design.

Two tables linked by a primary key / foreign key relationship:

    patients (patient_id PK)  1 ────<  many  appointments (appointment_id PK,
                                                           patient_id FK -> patients)

One patient can have many appointments; every appointment belongs to exactly
one existing patient.
"""

import logging
import sqlite3
from pathlib import Path

import pandas as pd

# Part F/G: this module now reports through logging instead of print
logger = logging.getLogger(__name__)

BASE_DIR = Path(__file__).parent
DB_PATH = BASE_DIR / "hospital.db"
DATA_DIR = BASE_DIR / "data"


def get_connection(db_path=DB_PATH):
    """Open the SQLite database (the file is created if it does not exist)."""
    conn = sqlite3.connect(db_path)
    # SQLite only enforces foreign keys when this setting is switched on.
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def create_tables(conn):
    """Create the patients and appointments tables.

    Existing tables are dropped first so every run starts from a clean,
    identical database (useful for a repeatable demo).
    """
    conn.executescript("""
        DROP TABLE IF EXISTS appointments;
        DROP TABLE IF EXISTS patients;

        CREATE TABLE patients (
            patient_id   INTEGER PRIMARY KEY,
            first_name   TEXT    NOT NULL,
            last_name    TEXT    NOT NULL,
            age          INTEGER CHECK (age >= 0),
            gender       TEXT,
            birth_date   TEXT,
            blood_group  TEXT,
            height_cm    REAL,
            weight_kg    REAL,
            phone        TEXT,
            email        TEXT,
            city         TEXT
        );

        CREATE TABLE appointments (
            appointment_id   INTEGER PRIMARY KEY,
            patient_id       INTEGER NOT NULL,
            department       TEXT    NOT NULL,
            doctor           TEXT    NOT NULL,
            diagnosis        TEXT,
            appointment_date TEXT    NOT NULL,
            fee              REAL    CHECK (fee >= 0),
            status           TEXT    CHECK (status IN ('Scheduled', 'Completed', 'Cancelled')),
            FOREIGN KEY (patient_id) REFERENCES patients (patient_id) ON DELETE CASCADE
        );
    """)
    conn.commit()


def show_schema(conn):
    """Print each table's columns, its primary key and its foreign keys."""
    for table in ("patients", "appointments"):
        # print() replaced with logger.info() so the schema is also saved in the log file
        logger.info("Table: %s", table)
        for _, name, col_type, _, _, is_pk in conn.execute(f"PRAGMA table_info({table})"):
            logger.info("    %-18s%-10s%s", name, col_type, "PRIMARY KEY" if is_pk else "")

        for fk in conn.execute(f"PRAGMA foreign_key_list({table})"):
            # fk = (id, seq, parent_table, from_column, to_column, on_update, on_delete, match)
            logger.info("    FOREIGN KEY: %s -> %s(%s)  ON DELETE %s", fk[3], fk[2], fk[4], fk[6])


def load_csv_data(conn):
    """Read both CSV files into DataFrames and store them in the tables.

    Patients are loaded first: appointments refer to them through the
    foreign key, so the patients must already exist.
    """
    patients = pd.read_csv(DATA_DIR / "patients.csv")
    appointments = pd.read_csv(DATA_DIR / "appointments.csv")

    # if_exists="append" keeps the table design from create_tables().
    patients.to_sql("patients", conn, if_exists="append", index=False)
    appointments.to_sql("appointments", conn, if_exists="append", index=False)
    conn.commit()


def count_rows(conn, table):
    """Return the number of rows in a table."""
    return conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]


def check_foreign_key(conn):
    """Show that the foreign key works: an appointment for a patient
    who does not exist is rejected by the database."""
    try:
        conn.execute(
            "INSERT INTO appointments (patient_id, department, doctor, appointment_date, fee, status) "
            "VALUES (9999, 'Cardiology', 'Dr. Layla Hassan', '2026-12-20', 50, 'Scheduled')"
        )
        conn.commit()
        # If we get here the database accepted a bad row, which is a real problem
        logger.error("Appointment for patient 9999 was accepted: foreign key is NOT enforced!")
    except sqlite3.IntegrityError as error:
        conn.rollback()
        # print() replaced with logger.error(): booking for a patient who doesn't exist failed
        logger.error("Could not book appointment for patient 9999 (patient does not exist): %s", error)