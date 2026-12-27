import os
import shutil
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from app.qa_service import QAService

app = FastAPI(title="Local On-Device Document AI Assistant")
qa_service = QAService(chunk_size=600, overlap=100)

DATA_DIR = os.path.join(os.getcwd(), "data")
DEFAULT_PDF = os.path.join(DATA_DIR, "curriculum.pdf")
TEMPLATE_PATH = os.path.join(os.path.dirname(__file__), "templates", "index.html")

os.makedirs(DATA_DIR, exist_ok=True)


@app.on_event("startup")
def startup_load_default_pdf():
    if os.path.exists(DEFAULT_PDF):
        try:
            qa_service.load_pdf(DEFAULT_PDF)
        except Exception as exc:
            print(f"[Startup Warning] Could not auto-load {DEFAULT_PDF}: {exc}")


class QuestionRequest(BaseModel):
    question: str
    top_k: int = 3


@app.get("/", response_class=HTMLResponse)
def serve_ui():
    if not os.path.exists(TEMPLATE_PATH):
        return HTMLResponse("<h1>UI template not found. Use /docs for API.</h1>")
    with open(TEMPLATE_PATH, "r", encoding="utf-8") as f:
        return HTMLResponse(f.read())


@app.get("/health")
def health_check():
    return {"status": "ok", "service": "local-ai-assistant"}


@app.get("/status")
def document_status():
    return qa_service.get_status()


@app.post("/upload")
async def upload_pdf(file: UploadFile = File(...)):
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")

    save_path = os.path.join(DATA_DIR, file.filename)
    try:
        with open(save_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        result = qa_service.load_pdf(save_path)
        return {"message": "PDF processed and indexed successfully.", **result}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@app.post("/ask")
def ask_question(payload: QuestionRequest):
    if not payload.question.strip():
        raise HTTPException(status_code=400, detail="Question cannot be empty.")
    try:
        return qa_service.ask(payload.question, top_k=payload.top_k)
    except RuntimeError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except ConnectionError as exc:
        raise HTTPException(status_code=503, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))