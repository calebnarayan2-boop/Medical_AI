import sounddevice as sd
import numpy as np
from scipy.io.wavfile import write
from pathlib import Path
from speech_to_text import transcribe_audio

SAMPLE_RATE = 16000
DURATION = 10

audio_path = Path(__file__).parent / "live_recording.wav"

print("Speak now... Recording for 10 seconds.")

recording = sd.rec(
    int(DURATION * SAMPLE_RATE),
    samplerate=SAMPLE_RATE,
    channels=1,
    dtype="int16"
)

sd.wait()

write(audio_path, SAMPLE_RATE, recording)

print("Recording complete. Processing speech...")

result = transcribe_audio(audio_path)

print("\nYou said:")
print(result["text"])

print("\nDetected language:")
print(result["language"])