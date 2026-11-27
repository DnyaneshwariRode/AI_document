from pathlib import Path

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from app.config import UPLOAD_DIR
from app.ingestion.extract import SUPPORTED_EXTENSIONS

app = FastAPI(title="AI Document Chatbot")

# Lets the React dev server (Vite, port 5173) call this API from the browser.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class AskRequest(BaseModel):
    question: str


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/upload")
async def upload(file: UploadFile = File(...)):
    name = Path(file.filename or "").name  # drop any folder parts from the name
    suffix = Path(name).suffix.lower()
    if suffix not in SUPPORTED_EXTENSIONS:
        raise HTTPException(status_code=400, detail=f"Unsupported file type: {suffix or 'none'}")

    (UPLOAD_DIR / name).write_bytes(await file.read())

    # TODO (Day 3): extract_pages -> chunk_pages -> embed_texts -> store
    return {"filename": name, "status": "saved"}


@app.post("/ask")
def ask(req: AskRequest):
    # TODO (Day 4): retrieve chunks, call the LLM, return answer and sources
    raise HTTPException(status_code=501, detail="Not built yet (Day 4)")
