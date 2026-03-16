import sqlite3

from database.model import PATIENT_TABLE_SCHEMA

DB_NAME = "patients.db"


def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute(PATIENT_TABLE_SCHEMA)
    conn.commit()
    conn.close()


def insert_patient(age, gender, weight, symptoms, summary):
    init_db()

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute(
        """
        INSERT INTO patients(age, gender, weight, symptoms, summary)
        VALUES (?, ?, ?, ?, ?)
        """,
        (age, gender, weight, symptoms, summary),
    )
    conn.commit()
    conn.close()


def fetch_all_patients():
    init_db()

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM patients ORDER BY created_at DESC")
    rows = cursor.fetchall()
    conn.close()
    return rows
