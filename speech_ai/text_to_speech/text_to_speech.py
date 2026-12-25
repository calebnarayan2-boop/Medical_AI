
import pyttsx3


engine = pyttsx3.init()

engine.setProperty("rate", 165)
engine.setProperty("volume", 1.0)


def speak_text(text):

    if not text or not text.strip():
        return

    engine.say(text)
    engine.runAndWait()

def generate_audio(text, output_path):

    if not text or not text.strip():
        raise ValueError("Text cannot be empty")

    engine.save_to_file(text, str(output_path))
    engine.runAndWait()

    return output_path
