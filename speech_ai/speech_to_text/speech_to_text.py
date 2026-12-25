
import whisper
from pathlib import Path

model = None


def get_model():
    global model

    if model is None:
        model = whisper.load_model("base")

    return model


def transcribe_audio(audio_path):

    audio_path = Path(audio_path)

    if not audio_path.exists():
        raise FileNotFoundError("Audio file not found")

    whisper_model = get_model()

    result = whisper_model.transcribe(
        str(audio_path),
        fp16=False
    )

    return {
        "text": result["text"].strip(),
        "language": result.get("language", "unknown")
    }

