"""
Part C - Connecting SQLite with Python.

Insert, update and delete records using parameterised SQL. The "?"
placeholders let sqlite3 fill in the values safely, which prevents SQL
injection. Records are retrieved into pandas DataFrames, and two queries
use the logical operators AND, OR and NOT.
"""

import pandas as pd

# Query 1 - AND + OR:
# female patients older than 35 whose blood group is O+ or O-.
QUERY_1 = """
    SELECT patient_id, first_name, last_name, age, gender, blood_group
    FROM patients
    WHERE gender = 'female'
      AND age > 35
      AND (blood_group = 'O+' OR blood_group = 'O-')
    ORDER BY age DESC
"""

# Query 2 - AND + OR + NOT (joins both tables through the foreign key):
# Cardiology or Neurology appointments costing more than 80 OMR
# that were not cancelled.
QUERY_2 = """
    SELECT a.appointment_id,
           p.first_name || ' ' || p.last_name AS patient,
           a.department, a.doctor, a.appointment_date, a.fee, a.status
    FROM appointments AS a
    JOIN patients AS p ON p.patient_id = a.patient_id
    WHERE (a.department = 'Cardiology' OR a.department = 'Neurology')
      AND a.fee > 80
      AND NOT a.status = 'Cancelled'
    ORDER BY a.fee DESC
"""


# ---------------------------------------------------------------- insert ----

def insert_patient(conn, first_name, last_name, age, gender, blood_group,
                   birth_date=None, height_cm=None, weight_kg=None,
                   phone=None, email=None, city=None):
    """Add a new patient and return the ID the database gave them."""
    cursor = conn.execute(
        """INSERT INTO patients (first_name, last_name, age, gender, birth_date,
                                 blood_group, height_cm, weight_kg, phone, email, city)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (first_name, last_name, age, gender, birth_date,
         blood_group, height_cm, weight_kg, phone, email, city),
    )
    conn.commit()
    return cursor.lastrowid


def insert_appointment(conn, patient_id, department, doctor, diagnosis,
                       appointment_date, fee, status="Scheduled"):
    """Book an appointment for an existing patient and return its ID."""
    cursor = conn.execute(
        """INSERT INTO appointments (patient_id, department, doctor, diagnosis,
                                     appointment_date, fee, status)
           VALUES (?, ?, ?, ?, ?, ?, ?)""",
        (patient_id, department, doctor, diagnosis, appointment_date, fee, status),
    )
    conn.commit()
    return cursor.lastrowid


# ---------------------------------------------------------------- update ----

def update_appointment_status(conn, appointment_id, new_status):
    """Change an appointment's status. Returns the number of rows changed."""
    cursor = conn.execute(
        "UPDATE appointments SET status = ? WHERE appointment_id = ?",
        (new_status, appointment_id),
    )
    conn.commit()
    return cursor.rowcount


def update_patient_phone(conn, patient_id, new_phone):
    """Change a patient's phone number. Returns the number of rows changed."""
    cursor = conn.execute(
        "UPDATE patients SET phone = ? WHERE patient_id = ?",
        (new_phone, patient_id),
    )
    conn.commit()
    return cursor.rowcount


# ---------------------------------------------------------------- delete ----

def delete_appointment(conn, appointment_id):
    """Remove one appointment. Returns the number of rows deleted."""
    cursor = conn.execute(
        "DELETE FROM appointments WHERE appointment_id = ?", (appointment_id,)
    )
    conn.commit()
    return cursor.rowcount


def delete_patient(conn, patient_id):
    """Remove a patient. Because of ON DELETE CASCADE, the database also
    removes all of that patient's appointments automatically."""
    cursor = conn.execute("DELETE FROM patients WHERE patient_id = ?", (patient_id,))
    conn.commit()
    return cursor.rowcount


# ------------------------------------------------- retrieve to DataFrames ----

def fetch_dataframe(conn, sql, params=()):
    """Run any SELECT statement and return the result as a DataFrame."""
    return pd.read_sql_query(sql, conn, params=params)


def get_all_patients(conn):
    """All patients as a DataFrame."""
    return fetch_dataframe(conn, "SELECT * FROM patients ORDER BY patient_id")


def get_patient(conn, patient_id):
    """One patient's main details as a DataFrame (one row)."""
    return fetch_dataframe(conn, """
        SELECT patient_id, first_name, last_name, age, gender, blood_group, phone, city
        FROM patients WHERE patient_id = ?""", (patient_id,))


def get_appointment(conn, appointment_id):
    """One appointment as a DataFrame (one row)."""
    return fetch_dataframe(
        conn, "SELECT * FROM appointments WHERE appointment_id = ?", (appointment_id,)
    )


def get_appointment_with_patient(conn, appointment_id):
    """An appointment joined with its patient's name and phone."""
    return fetch_dataframe(conn, """
        SELECT a.appointment_id, p.first_name, p.last_name, p.phone, a.status
        FROM appointments AS a
        JOIN patients AS p ON p.patient_id = a.patient_id
        WHERE a.appointment_id = ?""", (appointment_id,))


def get_all_appointments(conn):
    """All appointments with the patient's name, as a DataFrame."""
    return fetch_dataframe(conn, """
        SELECT a.*, p.first_name || ' ' || p.last_name AS patient
        FROM appointments AS a
        JOIN patients AS p ON p.patient_id = a.patient_id
        ORDER BY a.appointment_id
    """)


def run_query_1(conn):
    """Female patients over 35 with blood group O+ or O- (AND, OR)."""
    return fetch_dataframe(conn, QUERY_1)


def run_query_2(conn):
    """Non-cancelled Cardiology/Neurology appointments over 80 OMR (AND, OR, NOT)."""
    return fetch_dataframe(conn, QUERY_2)
