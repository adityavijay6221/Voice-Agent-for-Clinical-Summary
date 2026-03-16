import re

def clean_age(text):
    match = re.search(r"\d+", text)
    if match:
        return match.group()
    return text


def clean_weight(text):
    match = re.search(r"\d+", text)
    if match:
        return match.group()
    return text


def clean_gender(text):
    text = text.lower()

    if "male" in text or "mail" in text or "ميل" in text:
        return "Male"

    if "female" in text or "femail" in text:
        return "Female"

    return text