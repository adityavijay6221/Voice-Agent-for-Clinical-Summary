QUESTIONS = [
    "What is your age?",
    "What is your gender?",
    "What is your weight in kilograms?",
    "Please describe your symptoms.",
]

FIELDS = ["age", "gender", "weight", "symptoms"]


def build_empty_patient_data():
    return {
        "age": None,
        "gender": None,
        "weight": None,
        "symptoms": None,
    }


def get_question_for_step(step):
    if 0 <= step < len(QUESTIONS):
        return QUESTIONS[step]
    return None


def get_field_for_step(step):
    if 0 <= step < len(FIELDS):
        return FIELDS[step]
    return None


def is_intake_complete(step):
    return step >= len(FIELDS)
