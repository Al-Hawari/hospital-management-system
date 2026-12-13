"""
Dataset preparation (run once).

Creates the two CSV files the project is built on:
    data/patients.csv      - 208 patients taken from the DummyJSON users API
    data/appointments.csv  - 500 appointments generated with a fixed random seed

DummyJSON has no medical data, so the appointments are generated here and
linked to real patient IDs. The fixed seed means the same rows are produced
every time the script runs.

Only hospital-relevant fields are kept from DummyJSON. The fake passwords,
SSNs, bank cards, crypto wallets and IP addresses in the source are dropped
on purpose: a hospital system has no reason to store them.

Usage:
    python prepare_data.py
"""

import json
import logging
import random
import urllib.request
from datetime import date, timedelta
from pathlib import Path

import pandas as pd

from Part_G_Logging import setup_logging

logger = logging.getLogger("prepare_data")

DATA_DIR = Path(__file__).parent / "data"
SOURCE_URL = "https://dummyjson.com/users?limit=0"   # limit=0 returns all users
NUM_APPOINTMENTS = 500
SEED = 42
TODAY = date(2026, 12, 9)

# Each department has its own doctors, typical diagnoses and fee range (OMR).
DEPARTMENTS = {
    "Cardiology": {
        "doctors": ["Dr. Layla Hassan", "Dr. Daniel Reed"],
        "diagnoses": ["Hypertension", "Arrhythmia", "Chest Pain"],
        "fee_range": (40, 120),
    },
    "Neurology": {
        "doctors": ["Dr. Omar Khalid", "Dr. Emma Brooks"],
        "diagnoses": ["Migraine", "Epilepsy", "Vertigo"],
        "fee_range": (45, 130),
    },
    "Orthopedics": {
        "doctors": ["Dr. Yusuf Nasser", "Dr. Grace Miller"],
        "diagnoses": ["Fracture", "Back Pain", "Sports Injury"],
        "fee_range": (35, 110),
    },
    "Dermatology": {
        "doctors": ["Dr. Mariam Saleh"],
        "diagnoses": ["Eczema", "Acne", "Psoriasis"],
        "fee_range": (20, 60),
    },
    "Endocrinology": {
        "doctors": ["Dr. Ahmed Rashid"],
        "diagnoses": ["Type 2 Diabetes", "Thyroid Disorder"],
        "fee_range": (30, 90),
    },
    "General Medicine": {
        "doctors": ["Dr. Noor Al-Balushi", "Dr. Peter Walsh"],
        "diagnoses": ["Flu", "Fever", "Routine Check-up"],
        "fee_range": (10, 35),
    },
}


def fetch_dummyjson_users(url=SOURCE_URL):
    """Download all users from DummyJSON and return them as a list of dicts."""
    request = urllib.request.Request(url, headers={"User-Agent": "hospital-management-system"})
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)["users"]


def to_iso_date(text):
    """DummyJSON dates look like '1996-5-30'; convert to '1996-05-30'."""
    year, month, day = (int(part) for part in text.split("-"))
    return date(year, month, day).isoformat()


def build_patients(users):
    """Keep only the fields a hospital needs, with database-friendly names."""
    rows = []
    for user in users:
        rows.append({
            "patient_id": user["id"],
            "first_name": user["firstName"],
            "last_name": user["lastName"],
            "age": user["age"],
            "gender": user["gender"],
            "birth_date": to_iso_date(user["birthDate"]),
            "blood_group": user["bloodGroup"],
            "height_cm": user["height"],
            "weight_kg": user["weight"],
            "phone": user["phone"],
            "email": user["email"],
            "city": user["address"]["city"],
        })
    return pd.DataFrame(rows)


def build_appointments(patient_ids, count=NUM_APPOINTMENTS, seed=SEED):
    """Generate appointments linked to existing patient IDs."""
    rng = random.Random(seed)
    rows = []
    for _ in range(count):
        department = rng.choice(list(DEPARTMENTS))
        info = DEPARTMENTS[department]
        status = rng.choices(["Completed", "Scheduled", "Cancelled"], weights=[60, 25, 15])[0]

        # Scheduled visits are in the future; completed/cancelled ones are in the past.
        if status == "Scheduled":
            visit = TODAY + timedelta(days=rng.randint(1, 80))
        else:
            visit = TODAY - timedelta(days=rng.randint(1, 340))

        low, high = info["fee_range"]
        rows.append({
            "patient_id": rng.choice(patient_ids),
            "department": department,
            "doctor": rng.choice(info["doctors"]),
            "diagnosis": rng.choice(info["diagnoses"]),
            "appointment_date": visit.isoformat(),
            "fee": rng.randrange(low, high + 1, 5),
            "status": status,
        })

    appointments = pd.DataFrame(rows).sort_values("appointment_date", ignore_index=True)
    appointments.insert(0, "appointment_id", range(1, len(appointments) + 1))
    return appointments


def main():
    DATA_DIR.mkdir(exist_ok=True)

    users = fetch_dummyjson_users()
    patients = build_patients(users)
    patients.to_csv(DATA_DIR / "patients.csv", index=False)
    logger.info("Saved %d patients to data/patients.csv", len(patients))

    appointments = build_appointments(patients["patient_id"].tolist())
    appointments.to_csv(DATA_DIR / "appointments.csv", index=False)
    logger.info("Saved %d appointments to data/appointments.csv", len(appointments))


if __name__ == "__main__":
    setup_logging()
    main()
