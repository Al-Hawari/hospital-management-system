"""
Part E - API integration.

Steps:
  1. Fetch users from the DummyJSON public API (https://dummyjson.com/users)
  2. Save the raw response to a JSON file
  3. Turn the users into a pandas DataFrame that matches the patients table
  4. Store them in the SQLite database
  5. Read them back from the database and write the output as JSON
"""

import json
import logging
import sqlite3
from pathlib import Path

import pandas as pd
import requests

# Logger for this module, messages show up as "Part_E_ApiIntegration" in the log
logger = logging.getLogger(__name__)

# Public API, no key needed
API_URL = "https://dummyjson.com/users"

# Where files are saved
BASE_DIR = Path(__file__).parent
RAW_JSON_PATH = BASE_DIR / "data" / "api_raw_response.json"        # exactly what the API sent
OUTPUT_JSON_PATH = BASE_DIR / "output" / "patients_from_api.json"  # our JSON output from the database

# How each API field maps to a column in the patients table.
# "address.city" is the nested city field after flattening with json_normalize.
COLUMN_MAP = {
    "id": "patient_id",
    "firstName": "first_name",
    "lastName": "last_name",
    "age": "age",
    "gender": "gender",
    "birthDate": "birth_date",
    "bloodGroup": "blood_group",
    "height": "height_cm",
    "weight": "weight_kg",
    "phone": "phone",
    "email": "email",
    "address.city": "city",
}

# Insert a patient, or update them if that patient_id is already in the table.
# We use ON CONFLICT ... DO UPDATE and NOT "INSERT OR REPLACE": REPLACE deletes
# the old row first, and ON DELETE CASCADE would then wipe that patient's
# appointments. (This was Bug 3 in the debugging report.)
UPSERT_SQL = """
    INSERT INTO patients (patient_id, first_name, last_name, age, gender, birth_date,
                          blood_group, height_cm, weight_kg, phone, email, city)
    VALUES (:patient_id, :first_name, :last_name, :age, :gender, :birth_date,
            :blood_group, :height_cm, :weight_kg, :phone, :email, :city)
    ON CONFLICT (patient_id) DO UPDATE SET
        first_name  = excluded.first_name,
        last_name   = excluded.last_name,
        age         = excluded.age,
        gender      = excluded.gender,
        birth_date  = excluded.birth_date,
        blood_group = excluded.blood_group,
        height_cm   = excluded.height_cm,
        weight_kg   = excluded.weight_kg,
        phone       = excluded.phone,
        email       = excluded.email,
        city        = excluded.city
"""


def fetch_patients(limit=100, url=API_URL, timeout=10):
    """Download users from the API and return them as a list of dictionaries.

    If the request fails for any reason, the error is logged and we fall back
    to the copy saved on the last successful run (so a live demo still works
    without internet).
    """
    try:
        logger.info("Requesting %d users from %s", limit, url)
        # timeout stops the program from hanging forever if the server doesn't answer
        response = requests.get(url, params={"limit": limit}, timeout=timeout)
        # Turns 4xx/5xx status codes (e.g. 404, 500) into an HTTPError we can catch
        response.raise_for_status()

        data = response.json()
        # DummyJSON wraps the list in a "users" key (unlike JSONPlaceholder,
        # which returns a plain list). See Bug 1 in the debugging report.
        users = data["users"]
        logger.info("API returned %d users (HTTP %d)", len(users), response.status_code)

        save_raw_json(data)
        return users

    # Each kind of failure gets its own message so the log says what went wrong
    except requests.exceptions.Timeout:
        logger.error("The API did not answer within %d seconds", timeout)
    except requests.exceptions.ConnectionError as error:
        logger.error("Could not connect to the API: %s", error)
    except requests.exceptions.HTTPError as error:
        logger.error("The API returned an error status: %s", error)
    except (ValueError, KeyError) as error:
        # ValueError = the body wasn't valid JSON, KeyError = no "users" key
        logger.error("The API response was not in the expected format: %s", error)

    # Only reached if one of the errors above happened
    return load_cached_users()


def save_raw_json(data, path=RAW_JSON_PATH):
    """Save the API response exactly as received."""
    path.parent.mkdir(exist_ok=True)
    with open(path, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=2)
    logger.info("Saved raw API response to %s", path.relative_to(BASE_DIR))


def load_cached_users(path=RAW_JSON_PATH):
    """Fallback: read the users from the JSON file saved on an earlier run."""
    if not path.exists():
        logger.error("No saved API data found either, continuing with no API patients")
        return []

    with open(path, encoding="utf-8") as file:
        users = json.load(file)["users"]
    # WARNING, not ERROR: the program can carry on, but the data may be old
    logger.warning("Using %d users from the saved copy %s (may be out of date)",
                   len(users), path.name)
    return users


def users_to_dataframe(users):
    """Turn the list of API users into a DataFrame with the patients table's columns."""
    # Nothing to convert: return an empty DataFrame that still has the right columns
    if not users:
        logger.warning("No users to convert, returning an empty DataFrame")
        return pd.DataFrame(columns=list(COLUMN_MAP.values()))

    # json_normalize flattens nested fields, e.g. {"address": {"city": ...}} becomes "address.city"
    df = pd.json_normalize(users)

    # If the API ever drops a field, add it as empty instead of crashing
    missing = [field for field in COLUMN_MAP if field not in df.columns]
    if missing:
        logger.warning("API response is missing fields %s, they will be left empty", missing)
        for field in missing:
            df[field] = None

    # Keep only the fields we need and rename them to our column names
    df = df[list(COLUMN_MAP)].rename(columns=COLUMN_MAP)
        # The API sends dates without leading zeros ("1996-5-30"), but the CSV data uses
    # "1996-05-30". Convert them to the same YYYY-MM-DD format before storing.
    df["birth_date"] = pd.to_datetime(df["birth_date"], format="%Y-%m-%d", errors="coerce").dt.strftime("%Y-%m-%d")

    # first_name and last_name are NOT NULL in the table, so drop rows without them
    before = len(df)
    df = df.dropna(subset=["patient_id", "first_name", "last_name"])
    if len(df) < before:
        logger.warning("Dropped %d users with no id or name", before - len(df))

    logger.info("Built a DataFrame with %d rows and %d columns", df.shape[0], df.shape[1])
    return df


def store_patients(conn, df):
    """Insert (or update) every patient in the DataFrame. Returns how many were saved."""
    if df.empty:
        logger.warning("No patients to store")
        return 0

    # Count first, so we can tell how many rows are new and how many were updates
    before = conn.execute("SELECT COUNT(*) FROM patients").fetchone()[0]

    try:
        # Each DataFrame row becomes a dict like {"patient_id": 1, "first_name": "Emily", ...}
        conn.executemany(UPSERT_SQL, df.to_dict("records"))
        conn.commit()  # without commit the rows would be lost when the program closes
    except sqlite3.Error as error:
        # Undo the half-finished insert so the database stays consistent
        conn.rollback()
        logger.error("Could not store patients in the database: %s", error)
        raise

    after = conn.execute("SELECT COUNT(*) FROM patients").fetchone()[0]
    new_rows = after - before
    logger.info("Stored %d patients from the API (%d new, %d updated)",
                len(df), new_rows, len(df) - new_rows)
    return len(df)


def save_json_output(conn, path=OUTPUT_JSON_PATH):
    """Read the patients back from the database and write them out as JSON."""
    # Read straight into a DataFrame with pandas
    df = pd.read_sql_query(
        "SELECT patient_id, first_name, last_name, age, gender, blood_group, city "
        "FROM patients ORDER BY patient_id",
        conn,
    )

    path.parent.mkdir(exist_ok=True)
    # orient="records" gives a list of objects: [{"patient_id": 1, ...}, ...]
    df.to_json(path, orient="records", indent=2)
    logger.info("Wrote %d patients as JSON to %s", len(df), path.relative_to(BASE_DIR))
    return df
