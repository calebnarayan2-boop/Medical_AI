
import json
import time
import os

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.concurrency import run_in_threadpool
from pydantic import BaseModel
from pathlib import Path
from uuid import uuid4

from document_ai.document_reader import read_document
from document_ai.classifier1 import classify_document
from document_ai.medical_extractor import extract_medical_information
from document_ai.medical_interpreter import interpret_measurements
from document_ai.medical_summary import generate_medical_summary
from document_ai.medical_report import generate_readable_report


CLOUD_LITE_MODE = os.getenv(
    "CLOUD_LITE_MODE", "false"
).lower() == "true"


app = FastAPI(
    title="Medical AI",
    description="Multimodal Medical Assistance System",
    version="1.0.0"
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://medicalai12.vercel.app"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


UPLOAD_DIR = Path(__file__).parent.parent / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)

REPORT_CONTEXTS = {}


class SpeechRequest(BaseModel):
    text: str


class ChatRequest(BaseModel):
    message: str
    medical_context: str = ""
    report_id: str | None = None


@app.get("/")
def home():
    return {
        "message": "Medical AI is running",
        "status": "active"
    }


# MEDICAL DOCUMENT ANALYSIS

@app.post("/documents/analyze")
async def analyze_document(file: UploadFile = File(...)):

    start_time = time.perf_counter()
    timings = {}

    if not file.filename:
        raise HTTPException(
            status_code=400,
            detail="Filename is missing"
        )

    extension = Path(file.filename).suffix.lower()

    if extension not in [".pdf", ".png", ".jpg", ".jpeg"]:
        raise HTTPException(
            status_code=400,
            detail="Unsupported file format"
        )

    file_path = UPLOAD_DIR / f"{uuid4().hex}{extension}"

    try:
        content = await file.read()

        if not content:
            raise HTTPException(
                status_code=400,
                detail="Empty file"
            )

        file_path.write_bytes(content)

        stage = time.perf_counter()

        text = await run_in_threadpool(
            read_document,
            file_path
        )

        timings["document_reading"] = round(
            time.perf_counter() - stage, 2
        )

        if not text or not text.strip():
            raise HTTPException(
                status_code=400,
                detail="Could not extract text from document"
            )

        stage = time.perf_counter()

        classification = await run_in_threadpool(
            classify_document,
            text
        )

        timings["classification"] = round(
            time.perf_counter() - stage, 2
        )

        stage = time.perf_counter()

        information = await run_in_threadpool(
            extract_medical_information,
            text,
            classification["category"]
        )

        timings["medical_extraction"] = round(
            time.perf_counter() - stage, 2
        )

        if classification["category"] == "Lab Reports":

            stage = time.perf_counter()

            measurements = information.get("measurements", [])

            interpretation = await run_in_threadpool(
                interpret_measurements,
                measurements
            )

            information["interpretation"] = interpretation

            timings["medical_interpretation"] = round(
                time.perf_counter() - stage, 2
            )

            stage = time.perf_counter()

            information["report_summary"] = await run_in_threadpool(
                generate_medical_summary,
                interpretation
            )

            timings["medical_summary"] = round(
                time.perf_counter() - stage, 2
            )

            stage = time.perf_counter()

            information["readable_report"] = generate_readable_report(
                information
            )

            timings["readable_report_generation"] = round(
                time.perf_counter() - stage, 2
            )

        report_id = uuid4().hex

        stage = time.perf_counter()

        medical_context = information.get("readable_report")

        if not medical_context:
            medical_context = json.dumps(
                information,
                indent=2,
                ensure_ascii=False
            )

        REPORT_CONTEXTS[report_id] = medical_context

        timings["context_storage"] = round(
            time.perf_counter() - stage, 2
        )

        timings["total_processing"] = round(
            time.perf_counter() - start_time, 2
        )

        print("\nDOCUMENT PROCESSING TIMES")
        print("-------------------------")

        for name, duration in timings.items():
            print(f"{name}: {duration} seconds")

        print("-------------------------\n")

        return {
            "report_id": report_id,
            "filename": file.filename,
            "classification": classification,
            "medical_information": information,
            "processing_times": timings
        }

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )

    finally:
        if file_path.exists():
            file_path.unlink()


# MEDICAL IMAGING CLASSIFICATION

@app.post("/imaging/classify")
async def classify_imaging(file: UploadFile = File(...)):

    if CLOUD_LITE_MODE:
        raise HTTPException(
            status_code=503,
            detail="Medical imaging classification is unavailable in this demo."
        )

    from imaging_ai.modality_classifier import classify_modality

    if not file.filename:
        raise HTTPException(
            status_code=400,
            detail="Filename is missing"
        )

    extension = Path(file.filename).suffix.lower()

    if extension not in [".png", ".jpg", ".jpeg"]:
        raise HTTPException(
            status_code=400,
            detail="Only PNG, JPG and JPEG images are supported"
        )

    file_path = UPLOAD_DIR / f"{uuid4().hex}{extension}"

    try:
        content = await file.read()

        if not content:
            raise HTTPException(
                status_code=400,
                detail="Empty file"
            )

        file_path.write_bytes(content)

        result = await run_in_threadpool(
            classify_modality,
            file_path
        )

        return {
            "filename": file.filename,
            "imaging_classification": result
        }

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )

    finally:
        if file_path.exists():
            file_path.unlink()


# TEXT TO SPEECH

@app.post("/speech/speak")
async def speech_speak(request: SpeechRequest):

    if CLOUD_LITE_MODE:
        raise HTTPException(
            status_code=503,
            detail="Text to speech is unavailable in this demo."
        )

    from speech_ai.text_to_speech.text_to_speech import generate_audio

    if not request.text.strip():
        raise HTTPException(
            status_code=400,
            detail="Text cannot be empty"
        )

    output_path = UPLOAD_DIR / f"{uuid4().hex}.wav"

    try:
        await run_in_threadpool(
            generate_audio,
            request.text,
            output_path
        )

        if not output_path.exists() or output_path.stat().st_size == 0:
            raise HTTPException(
                status_code=500,
                detail="Audio generation failed"
            )

        return FileResponse(
            path=output_path,
            media_type="audio/wav",
            filename="medical_ai_response.wav"
        )

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )


# SPEECH TO TEXT

@app.post("/speech/transcribe")
async def speech_transcribe(file: UploadFile = File(...)):

    if CLOUD_LITE_MODE:
        raise HTTPException(
            status_code=503,
            detail="Speech to text is unavailable in this demo."
        )

    from speech_ai.speech_to_text.speech_to_text import transcribe_audio

    if not file.filename:
        raise HTTPException(
            status_code=400,
            detail="Audio filename is missing"
        )

    extension = Path(file.filename).suffix.lower()

    if extension not in [
        ".wav", ".mp3", ".m4a", ".webm", ".ogg", ".mp4"
    ]:
        raise HTTPException(
            status_code=400,
            detail="Unsupported audio format"
        )

    audio_path = UPLOAD_DIR / f"{uuid4().hex}{extension}"

    try:
        content = await file.read()

        if not content:
            raise HTTPException(
                status_code=400,
                detail="Audio file is empty"
            )

        audio_path.write_bytes(content)

        result = await run_in_threadpool(
            transcribe_audio,
            audio_path
        )

        return {
            "transcription": result["text"],
            "language": result["language"]
        }

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )

    finally:
        if audio_path.exists():
            audio_path.unlink()


# MEDICAL AI CHATBOT

@app.post("/chat")
async def medical_chat(request: ChatRequest):

    if CLOUD_LITE_MODE:
        raise HTTPException(
            status_code=503,
            detail="Medical AI chatbot is unavailable in this demo."
        )

    from llm.medical_chatbot import chat_with_medical_ai

    if not request.message.strip():
        raise HTTPException(
            status_code=400,
            detail="Message cannot be empty"
        )

    try:
        context = request.medical_context

        print("Received report ID:", request.report_id)
        print("Stored report IDs:", list(REPORT_CONTEXTS.keys()))

        if request.report_id:

            if request.report_id not in REPORT_CONTEXTS:
                raise HTTPException(
                    status_code=404,
                    detail="Report not found. Please upload the report again."
                )

            context = REPORT_CONTEXTS[request.report_id]

        print(
            "Medical context length:",
            len(context) if context else 0
        )

        print(
            "Medical context preview:",
            str(context)[:500]
        )

        result = await run_in_threadpool(
            chat_with_medical_ai,
            request.message,
            context
        )

        return result

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )

