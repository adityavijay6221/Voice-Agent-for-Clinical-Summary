from database.patient_db import insert_patient


def store_patient_record(patient_data, summary):
    insert_patient(
        age=patient_data.get("age"),
        gender=patient_data.get("gender"),
        weight=patient_data.get("weight"),
        symptoms=patient_data.get("symptoms"),
        summary=summary,
    )
