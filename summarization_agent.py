import os

from dotenv import load_dotenv
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI

load_dotenv()

openai_api_key = os.getenv("OPENAI_API_KEY")

_llm = None


def _get_llm():
    global _llm
    if _llm is None:
        _llm = ChatOpenAI(model="gpt-4o-mini", openai_api_key=openai_api_key, temperature=0)
    return _llm


def summarize_patient_case(symptoms):
    symptoms = (symptoms or "").strip()
    if not symptoms:
        raise ValueError("Symptoms are required to generate a summary.")

    prompt = ChatPromptTemplate.from_messages(
        [
            (
                "system",
                (
                    "You are a clinical documentation assistant. "
                    "Create a concise and structured summary from the patient's symptoms."
                ),
            ),
            (
                "human",
                (
                    "Patient Symptoms:\n"
                    "{symptoms}\n\n"
                    "Generate these sections:\n"
                    "- Patient Conditions\n"
                    "- Symptoms\n"
                    "- Medications\n"
                    "- Clinical Findings\n"
                    "- Recommended Follow-up"
                ),
            ),
        ]
    )

    chain = prompt | _get_llm()
    response = chain.invoke({"symptoms": symptoms})
    return response.content
