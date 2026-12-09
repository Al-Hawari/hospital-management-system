"""
Part D - Export / Import the data.

Export three attributes (first_name, last_name, blood_group) from the
patients table into a CSV file, then import that CSV file back into Python
as a DataFrame.
"""

from pathlib import Path

import pandas as pd

EXPORT_DIR = Path(__file__).parent / "exports"
EXPORT_FILE = EXPORT_DIR / "patient_blood_groups.csv"

EXPORT_COLUMNS = ["first_name", "last_name", "blood_group"]


def export_to_csv(conn, path=EXPORT_FILE, columns=EXPORT_COLUMNS):
    """Write the chosen patient columns to a CSV file and return them."""
    sql = f"SELECT {', '.join(columns)} FROM patients ORDER BY last_name, first_name"
    data = pd.read_sql_query(sql, conn)

    Path(path).parent.mkdir(exist_ok=True)
    data.to_csv(path, index=False)
    return data


def import_from_csv(path=EXPORT_FILE):
    """Read a CSV file back into a DataFrame."""
    return pd.read_csv(path)
