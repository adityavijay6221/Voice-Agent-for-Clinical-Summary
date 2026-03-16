from gtts import gTTS
import os
import uuid


def speak(text):

    filename = f"audio_{uuid.uuid4()}.mp3"

    tts = gTTS(text=text, lang="en")

    tts.save(filename)

    return filename