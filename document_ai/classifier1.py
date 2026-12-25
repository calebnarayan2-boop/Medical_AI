
import joblib
from pathlib import Path

MODEL_PATH = Path(__file__).parent.parent / "models" / "model.pkl"

model = joblib.load(MODEL_PATH)

MEDICAL_KEYWORDS = [
    "patient", "diagnosis", "prescription", "doctor",
    "clinical", "medical", "hospital", "laboratory",
    "blood test", "radiology", "mri", "ct scan",
    "x-ray", "medication", "discharge", "symptoms",
    "treatment", "health", "report"
]

def classify_document(text):

    if not text or not text.strip():
        return {
            "category": "Unknown",
            "confidence": 0.0
        }

    text_lower = text.lower()

    keyword_matches = sum(
        1 for keyword in MEDICAL_KEYWORDS
        if keyword in text_lower
    )

    if keyword_matches < 2:
        return {
            "category": "Non-Medical Document",
            "confidence": 0.0
        }

    prediction = model.predict([text])[0]

    confidence = 0.0

    if hasattr(model, "predict_proba"):
        probabilities = model.predict_proba([text])[0]
        confidence = float(max(probabilities)) * 100

    return {
        "category": str(prediction),
        "confidence": round(confidence, 2)
    }

