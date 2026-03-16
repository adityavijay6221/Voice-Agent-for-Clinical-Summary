from processing.answer_cleaner import clean_age, clean_gender, clean_weight


def clean_patient_value(field_name, value):
    if field_name == "age":
        return clean_age(value)
    if field_name == "gender":
        return clean_gender(value)
    if field_name == "weight":
        return clean_weight(value)
    return value.strip() if isinstance(value, str) else value
