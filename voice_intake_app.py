import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import gradio as gr

from graph.voice_workflow import generate_summary, initialize_session, submit_answer
from ingestion.realtime_audio import transcribe_audio
from voice.text_to_speech import speak


session = initialize_session()


def start_conversation():
    global session
    session = initialize_session()
    opening_message = session["current_question"]
    return (
        opening_message,
        speak(opening_message),
        "",
        "",
        None,
        gr.update(interactive=False),
    )


def handle_audio(audio):
    global session

    if session.get("summary"):
        return (
            session["status_message"],
            None,
            session["patient_data"].get("symptoms") or "",
            session["summary"],
            None,
            gr.update(interactive=False),
        )

    if audio is None:
        prompt = session.get("current_question") or "Click Start New Intake to begin."
        return (
            prompt,
            speak(prompt),
            session["patient_data"].get("symptoms") or "",
            session.get("summary", ""),
            None,
            gr.update(interactive=session.get("ready_for_summary", False)),
        )

    text = transcribe_audio(audio)
    print("Transcribed:", text)

    if not text.strip():
        prompt = session.get("current_question") or "Please try recording again."
        retry_message = "I did not catch that. " + prompt
        return (
            retry_message,
            speak(retry_message),
            session["patient_data"].get("symptoms") or "",
            session.get("summary", ""),
            None,
            gr.update(interactive=session.get("ready_for_summary", False)),
        )

    result = submit_answer(text, session["current_step"], session["patient_data"])
    session.update(result)

    spoken_message = session["status_message"]
    return (
        session["status_message"],
        speak(spoken_message),
        session["patient_data"].get("symptoms") or "",
        "",
        None,
        gr.update(interactive=session.get("ready_for_summary", False)),
    )


def handle_generate_summary():
    global session

    if not session.get("ready_for_summary"):
        message = "Please answer all intake questions before generating the summary."
        return (
            message,
            speak(message),
            session["patient_data"].get("symptoms") or "",
            session.get("summary", ""),
            gr.update(interactive=False),
        )

    result = generate_summary(session["patient_data"])
    session.update(result)
    spoken_message = session["status_message"]

    return (
        session["status_message"],
        speak(spoken_message),
        session["patient_data"].get("symptoms") or "",
        session["summary"],
        gr.update(interactive=False),
    )


with gr.Blocks() as demo:
    gr.Markdown("# Voice Intake Agent")

    question_box = gr.Textbox(label="Voice Agent")

    question_audio = gr.Audio(
        autoplay=True,
        label="Voice Agent (TTS)"
    )

    audio_input = gr.Audio(
        sources=["microphone"],
        type="filepath",
        label="Speak your answer"
    )

    symptoms_box = gr.Textbox(
        label="Captured Symptoms",
        lines=4
    )

    summary_box = gr.Textbox(
        label="Clinical Summary",
        lines=8
    )

    generate_btn = gr.Button("Generate Summary", interactive=False)
    reset_btn = gr.Button("Start New Intake")

    demo.load(
        start_conversation,
        inputs=None,
        outputs=[question_box, question_audio, symptoms_box, summary_box, audio_input, generate_btn],
    )

    audio_input.change(
        handle_audio,
        inputs=audio_input,
        outputs=[question_box, question_audio, symptoms_box, summary_box, audio_input, generate_btn],
    )

    generate_btn.click(
        handle_generate_summary,
        inputs=None,
        outputs=[question_box, question_audio, symptoms_box, summary_box, generate_btn],
    )

    reset_btn.click(
        start_conversation,
        inputs=None,
        outputs=[question_box, question_audio, symptoms_box, summary_box, audio_input, generate_btn],
    )

if __name__ == "__main__":
    demo.launch(share=True)
