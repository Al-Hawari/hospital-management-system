"""
Hospital Management System - runs Parts B, C and D in order.

Usage:
    python main.py            run everything
    python main.py --pause    stop after each section (press Enter to go on),
                              handy for taking screenshots
"""

import sys

import pandas as pd

import crud
import database
import export_import

PAUSE = "--pause" in sys.argv


def section(title):
    """Print a clear heading so each part is easy to find in the output."""
    if PAUSE:
        input("\n[Press Enter for the next section]")
    print("\n" + "=" * 78)
    print(f"  {title}")
    print("=" * 78)


def main():
    pd.set_option("display.width", 120)
    pd.set_option("display.max_columns", 20)

    conn = database.get_connection()

    # ------------------------------------------------------------ Part B --
    section("PART B1 - Create tables with PRIMARY KEY and FOREIGN KEY")
    database.create_tables(conn)
    database.show_schema(conn)

    section("PART B2 - Load data from CSV files into the tables")
    database.load_csv_data(conn)
    print(f"patients:     {database.count_rows(conn, 'patients')} rows")
    print(f"appointments: {database.count_rows(conn, 'appointments')} rows")
    print("\nForeign key test:")
    database.check_foreign_key(conn)

    # ------------------------------------------------------------ Part C --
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
    print(f"New patient_id: {patient_id}   New appointment_id: {appointment_id}\n")
    print(crud.fetch_dataframe(conn, """
        SELECT patient_id, first_name, last_name, age, gender, blood_group, phone, city
        FROM patients WHERE patient_id = ?""", (patient_id,)))
    print()
    print(crud.fetch_dataframe(conn, "SELECT * FROM appointments WHERE appointment_id = ?", (appointment_id,)))

    section("PART C2 - UPDATE the appointment status and the patient's phone")
    crud.update_appointment_status(conn, appointment_id, "Completed")
    crud.update_patient_phone(conn, patient_id, "+968 9876 5432")
    print(crud.fetch_dataframe(conn, """
        SELECT a.appointment_id, p.first_name, p.last_name, p.phone, a.status
        FROM appointments AS a JOIN patients AS p ON p.patient_id = a.patient_id
        WHERE a.appointment_id = ?""", (appointment_id,)))
    print("\nStatus changed Scheduled -> Completed, phone changed to +968 9876 5432")

    section("PART C3 - DELETE an appointment, then a patient (cascade)")
    print(f"Appointments before: {database.count_rows(conn, 'appointments')}")
    crud.delete_appointment(conn, 2)
    print(f"Deleted appointment 2  -> appointments now: {database.count_rows(conn, 'appointments')}")
    crud.delete_patient(conn, patient_id)
    print(f"Deleted patient {patient_id}  -> patients now: {database.count_rows(conn, 'patients')}, "
          f"appointments now: {database.count_rows(conn, 'appointments')}")
    print(f"(patient {patient_id}'s appointment was removed automatically by ON DELETE CASCADE)")

    section("PART C4 - Retrieve records into DataFrames")
    patients_df = crud.get_all_patients(conn)
    appointments_df = crud.get_all_appointments(conn)
    print(f"patients_df: {patients_df.shape[0]} rows x {patients_df.shape[1]} columns")
    print(patients_df[["patient_id", "first_name", "last_name", "age",
                       "gender", "blood_group", "city"]].head())
    print(f"\nappointments_df: {appointments_df.shape[0]} rows x {appointments_df.shape[1]} columns")
    print(appointments_df[["appointment_id", "patient", "department",
                           "diagnosis", "appointment_date", "fee", "status"]].head())

    section("PART C5 - Query 1 (AND + OR)")
    print(crud.QUERY_1)
    print(crud.run_query_1(conn))

    section("PART C6 - Query 2 (AND + OR + NOT)")
    print(crud.QUERY_2)
    query_2 = crud.run_query_2(conn)
    print(f"{len(query_2)} matching appointments, first 10:")
    print(query_2.head(10))

    # ------------------------------------------------------------ Part D --
    section("PART D1 - Export three attributes to CSV")
    exported = export_import.export_to_csv(conn)
    print(f"Exported {len(exported)} rows, columns {list(exported.columns)}")
    print("File: exports/patient_blood_groups.csv\n")
    print(exported.head())

    section("PART D2 - Import the CSV file back into a DataFrame")
    imported = export_import.import_from_csv()
    print(f"Imported DataFrame: {imported.shape[0]} rows x {imported.shape[1]} columns\n")
    print(imported.head())
    print("\nPatients per blood group (from the imported DataFrame):")
    print(imported["blood_group"].value_counts().to_string())

    conn.close()
    print("\nDone. Database saved to hospital.db")


if __name__ == "__main__":
    main()
