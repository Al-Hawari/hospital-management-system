"""
Part C - Connecting SQLite with Python.

Insert, update and delete records using parameterised SQL. The "?"
placeholders let sqlite3 fill in the values safely, which prevents SQL
injection.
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
