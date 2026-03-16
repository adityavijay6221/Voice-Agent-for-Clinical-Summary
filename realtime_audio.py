from faster_whisper import WhisperModel

_model = None


def _get_model():
    global _model
    if _model is None:
        _model = WhisperModel("base")
    return _model


def transcribe_audio(audio_file):
    """
    Transcribe audio from Gradio microphone input
    using faster-whisper.
    """

    try:
        segments, _ = _get_model().transcribe(audio_file)

        text = " ".join(segment.text for segment in segments)

        return text.strip()

    except Exception as e:
        print("Transcription error:", e)
        return ""
