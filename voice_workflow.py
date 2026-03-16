from typing import Any, TypedDict

from langgraph.graph import END, START, StateGraph

from agents.cleaning_agent import clean_patient_value
from agents.intake_agent import (
    build_empty_patient_data,
    get_field_for_step,
    get_question_for_step,
    is_intake_complete,
)
from agents.storage_agent import store_patient_record
from agents.summarization_agent import summarize_patient_case


class VoiceWorkflowState(TypedDict, total=False):
    action: str
    transcript: str
    current_step: int
    latest_field: str
    patient_data: dict[str, Any]
    current_question: str
    ready_for_summary: bool
    summary: str
    status_message: str


def initialize_session():
    return {
        "current_step": 0,
        "patient_data": build_empty_patient_data(),
        "current_question": get_question_for_step(0),
        "ready_for_summary": False,
        "summary": "",
        "status_message": get_question_for_step(0),
    }


def _route_action(state: VoiceWorkflowState) -> str:
    if state.get("action") == "generate_summary":
        return "summarization_agent"
    return "intake_agent"


def _intake_agent_node(state: VoiceWorkflowState) -> VoiceWorkflowState:
    transcript = (state.get("transcript") or "").strip()
    if not transcript:
        question = get_question_for_step(state.get("current_step", 0)) or "Please start a new intake."
        return {
            "current_question": question,
            "status_message": question,
        }

    current_step = state.get("current_step", 0)
    latest_field = get_field_for_step(current_step)
    patient_data = dict(state.get("patient_data") or build_empty_patient_data())
    patient_data[latest_field] = transcript
    next_step = current_step + 1

    if is_intake_complete(next_step):
        return {
            "latest_field": latest_field,
            "patient_data": patient_data,
            "current_step": next_step,
            "current_question": "Click Generate Summary to continue.",
            "ready_for_summary": True,
            "status_message": "Symptoms captured. Click Generate Summary to create the clinical note.",
        }

    next_question = get_question_for_step(next_step)
    return {
        "latest_field": latest_field,
        "patient_data": patient_data,
        "current_step": next_step,
        "current_question": next_question,
        "ready_for_summary": False,
        "status_message": next_question,
    }


def _cleaning_agent_node(state: VoiceWorkflowState) -> VoiceWorkflowState:
    latest_field = state.get("latest_field")
    patient_data = dict(state.get("patient_data") or build_empty_patient_data())

    if latest_field:
        patient_data[latest_field] = clean_patient_value(latest_field, patient_data.get(latest_field))

    return {"patient_data": patient_data}


def _summarization_agent_node(state: VoiceWorkflowState) -> VoiceWorkflowState:
    patient_data = dict(state.get("patient_data") or build_empty_patient_data())
    summary = summarize_patient_case(patient_data.get("symptoms"))
    return {
        "summary": summary,
        "status_message": "Summary generated successfully.",
        "ready_for_summary": False,
    }


def _storage_agent_node(state: VoiceWorkflowState) -> VoiceWorkflowState:
    store_patient_record(state["patient_data"], state["summary"])
    return {
        "status_message": "Summary generated and stored. Click Start New Intake for the next patient.",
    }


answer_graph_builder = StateGraph(VoiceWorkflowState)
answer_graph_builder.add_node("intake_agent", _intake_agent_node)
answer_graph_builder.add_node("cleaning_agent", _cleaning_agent_node)
answer_graph_builder.add_edge(START, "intake_agent")
answer_graph_builder.add_edge("intake_agent", "cleaning_agent")
answer_graph_builder.add_edge("cleaning_agent", END)
answer_graph = answer_graph_builder.compile()


summary_graph_builder = StateGraph(VoiceWorkflowState)
summary_graph_builder.add_node("summarization_agent", _summarization_agent_node)
summary_graph_builder.add_node("storage_agent", _storage_agent_node)
summary_graph_builder.add_edge(START, "summarization_agent")
summary_graph_builder.add_edge("summarization_agent", "storage_agent")
summary_graph_builder.add_edge("storage_agent", END)
summary_graph = summary_graph_builder.compile()


def submit_answer(transcript, current_step, patient_data):
    result = answer_graph.invoke(
        {
            "action": "submit_answer",
            "transcript": transcript,
            "current_step": current_step,
            "patient_data": patient_data,
        }
    )
    return result


def generate_summary(patient_data):
    result = summary_graph.invoke(
        {
            "action": "generate_summary",
            "patient_data": patient_data,
        }
    )
    return result
