"""
Hospital Management System - main program. Runs every part in order:

  Part B  create the tables and load the CSV data
  Part C  insert, update, delete, DataFrames and the two queries
  Part E  fetch patients from the public API and store them
  Part D  export three attributes to CSV and import them back
  Part G  show INFO, WARNING and ERROR log messages

Parts B to D are profiled with cProfile (results in logs/profile_stats.txt).
Everything is logged to the terminal and to logs/hospital.log (no print()).

Usage:
    python main.py            run everything
    python main.py --pause    stop after each section (press Enter to go on),
                              handy for taking screenshots
"""

import cProfile
import logging
import pstats
import sqlite3
import sys

import pandas as pd

# Each part lives in its own file. "as" keeps the short names used in the code below.
import Part_B_Database as database
import Part_C_Crud as crud
import Part_D_ExportImport as export_import
import Part_E_ApiIntegration as api
from Part_G_Logging import LOG_DIR, setup_logging

logger = logging.getLogger("main")

PAUSE = "--pause" in sys.argv
PROFILE_PATH = LOG_DIR / "profile_stats.txt"


def section(title):
    """Log a clear heading so each part is easy to find in the output and the log file."""
    if PAUSE:
        input("\n[Press Enter for the next section]")
    logger.info("=" * 70)
    logger.info("  %s", title)
    logger.info("=" * 70)


def show(item):
    """Log a DataFrame, row or text on its own lines (this replaces print(item))."""
    if isinstance(item, (pd.DataFrame, pd.Series)):
        item = item.to_string()
    logger.info("\n%s", item)


# ---------------------------------------------------------------- Part B --
def run_part_b(conn):
    section("PART B1 - Create tables with PRIMARY KEY and FOREIGN KEY")
    database.create_tables(conn)
    database.show_schema(conn)

    section("PART B2 - Load data from CSV files into the tables")
    # Check the files are there first, so a missing file gives a clear warning
    if (database.DATA_DIR / "patients.csv").exists() and (database.DATA_DIR / "appointments.csv").exists():
        database.load_csv_data(conn)
    else:
        logger.warning("patients.csv / appointments.csv not found in the data folder, tables start empty")
    logger.info("patients:     %d rows", database.count_rows(conn, "patients"))
    logger.info("appointments: %d rows", database.count_rows(conn, "appointments"))
    logger.info("Foreign key test:")
    database.check_foreign_key(conn)


# ---------------------------------------------------------------- Part C --
def run_part_c(conn):
    section("PART C1 - INSERT a new patient and an appointment")
    patient_id = crud.insert_patient(
        conn, "Aisha", "Al-Harthi", 34, "female", "A+",
        birth_date="1992-03-14", height_cm=165.0, weight_kg=60.5,
        phone="+968 9123 4567", email="aisha.alharthi@example.com", city="Muscat",
    )
    appointment_id = crud.insert_appointment(
        conn, patient_id, "Cardiology", "Dr. Layla Hassan", "Chest Pain",
        "2026-12-15", 60,
    )
    logger.info("New patient_id: %s   New appointment_id: %s", patient_id, appointment_id)
    show(crud.get_patient(conn, patient_id))
    show(crud.get_appointment(conn, appointment_id))

    section("PART C2 - UPDATE the appointment status and the patient's phone")
    crud.update_appointment_status(conn, appointment_id, "Completed")
    crud.update_patient_phone(conn, patient_id, "+968 9876 5432")
    show(crud.get_appointment_with_patient(conn, appointment_id))
    logger.info("Status changed Scheduled -> Completed, phone changed to +968 9876 5432")

    section("PART C3 - DELETE an appointment, then a patient (cascade)")
    logger.info("Appointments before: %d", database.count_rows(conn, "appointments"))
    crud.delete_appointment(conn, 2)
    logger.info("Deleted appointment 2  -> appointments now: %d",
                database.count_rows(conn, "appointments"))
    crud.delete_patient(conn, patient_id)
    logger.info("Deleted patient %s  -> patients now: %d, appointments now: %d",
                patient_id, database.count_rows(conn, "patients"),
                database.count_rows(conn, "appointments"))
    logger.info("(patient %s's appointment was removed automatically by ON DELETE CASCADE)", patient_id)

    section("PART C4 - Retrieve records into DataFrames")
    patients_df = crud.get_all_patients(conn)
    appointments_df = crud.get_all_appointments(conn)
    logger.info("patients_df: %d rows x %d columns", patients_df.shape[0], patients_df.shape[1])
    show(patients_df[["patient_id", "first_name", "last_name", "age",
                      "gender", "blood_group", "city"]].head())
    logger.info("appointments_df: %d rows x %d columns", appointments_df.shape[0], appointments_df.shape[1])
    show(appointments_df[["appointment_id", "patient", "department",
                          "diagnosis", "appointment_date", "fee", "status"]].head())

    section("PART C5 - Query 1 (AND + OR)")
    show(crud.QUERY_1)
    show(crud.run_query_1(conn))

    section("PART C6 - Query 2 (AND + OR + NOT)")
    show(crud.QUERY_2)
    query_2 = crud.run_query_2(conn)
    logger.info("%d matching appointments, first 10:", len(query_2))
    show(query_2.head(10))


# ---------------------------------------------------------------- Part E --
def run_part_e(conn):
    section("PART E - Fetch patients from the public API and store them")
    users = api.fetch_patients(limit=100)       # API -> list of users (+ raw JSON file)
    api_df = api.users_to_dataframe(users)      # list -> DataFrame
    api.store_patients(conn, api_df)            # DataFrame -> patients table
    output_df = api.save_json_output(conn)      # patients table -> JSON output file
    logger.info("First patients in the JSON output:")
    show(output_df.head())


# ---------------------------------------------------------------- Part D --
def run_part_d(conn):
    section("PART D1 - Export three attributes to CSV")
    exported = export_import.export_to_csv(conn)
    logger.info("Exported %d rows, columns %s", len(exported), list(exported.columns))
    logger.info("File: exports/patient_blood_groups.csv")
    show(exported.head())

    section("PART D2 - Import the CSV file back into a DataFrame")
    imported = export_import.import_from_csv()
    logger.info("Imported DataFrame: %d rows x %d columns", imported.shape[0], imported.shape[1])
    show(imported.head())
    logger.info("Patients per blood group (from the imported DataFrame):")
    show(imported["blood_group"].value_counts())


def run_all_parts(conn):
    """Parts B, C, E and D in order, as one unit so they can be profiled together."""
    run_part_b(conn)
    run_part_c(conn)
    run_part_e(conn)   # before D, so the export includes the API patients
    run_part_d(conn)


# ---------------------------------------------------------------- Part G --
def find_patient(conn, patient_id):
    """Look up one patient by id. Logs INFO if found, WARNING if not."""
    row = conn.execute(
        "SELECT first_name, last_name, blood_group FROM patients WHERE patient_id = ?",
        (patient_id,),  # the ? placeholder keeps the query safe from SQL injection
    ).fetchone()
    if row is None:
        logger.warning("Patient %d not found in the database", patient_id)
        return None
    logger.info("Found patient %d: %s %s (blood group %s)", patient_id, *row)
    return row


def book_with_invalid_status(conn):
    """Try to save an appointment with a status the table doesn't allow. Logs ERROR."""
    try:
        conn.execute(
            "INSERT INTO appointments (patient_id, department, doctor, appointment_date, status) "
            "VALUES (1, 'Cardiology', 'Dr. Layla Hassan', '2026-12-20', 'Lost')"
        )
        conn.commit()
    except sqlite3.IntegrityError as error:
        conn.rollback()  # undo the failed insert
        logger.error("Could not save appointment with status 'Lost': %s", error)


def run_part_g_demo(conn):
    section("PART G - Logging levels: INFO, WARNING and ERROR")
    find_patient(conn, 1)            # INFO: the patient exists
    find_patient(conn, 9999)         # WARNING: no such patient
    book_with_invalid_status(conn)   # ERROR: the CHECK constraint rejects 'Lost'


def save_profile(profiler):
    """Write the 15 slowest functions (by cumulative time) to logs/profile_stats.txt."""
    with open(PROFILE_PATH, "w", encoding="utf-8") as file:
        stats = pstats.Stats(profiler, stream=file)
        stats.sort_stats("cumulative").print_stats(15)
    logger.info("Profiling done: %d function calls in %.3f seconds, details in %s",
                stats.total_calls, stats.total_tt, PROFILE_PATH.name)


def main():
    pd.set_option("display.width", 120)
    pd.set_option("display.max_columns", 20)

    setup_logging()
    logger.info("=== Hospital Management System started ===")
    conn = database.get_connection()

    try:
        if PAUSE:
            # Waiting for Enter would count as running time, so skip profiling here
            run_all_parts(conn)
            logger.info("Profiling skipped in --pause mode")
        else:
            # runcall() switches the profiler off again even if a part raises an error
            profiler = cProfile.Profile()
            profiler.runcall(run_all_parts, conn)
            save_profile(profiler)

        run_part_g_demo(conn)
        logger.info("Final row counts: patients=%d, appointments=%d",
                    database.count_rows(conn, "patients"), database.count_rows(conn, "appointments"))
    except Exception:
        # logger.exception logs at ERROR level and adds the full traceback
        logger.exception("The program stopped because of an unexpected error")
    finally:
        # Always close the connection, even after an error
        conn.close()
        logger.info("Done. Database saved to hospital.db")


if __name__ == "__main__":
    main()
