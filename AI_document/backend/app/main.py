from pathlib import Path

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.concurrency import run_in_threadpool
from fastapi.middleware.cors import CORSMiddleware
from openai import APIError
from pydantic import BaseModel
from pypdf.errors import PdfReadError

from app.config import CHUNK_OVERLAP, CHUNK_SIZE, UPLOAD_DIR
from app.ingestion.extract import SUPPORTED_EXTENSIONS, extract_pages
from app.rag.chunker import chunk_pages
from app.rag.embeddings import embed_texts
from app.rag.qa import answer_question
from app.rag.store import add_chunks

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
    doc_id: str | None = None  # optional: search only this document (its file name)


def index_document(path: Path) -> dict:
    """Extract, chunk, embed and store one file. Runs in a worker thread."""
    pages = extract_pages(path)
    chunks = chunk_pages(pages, size=CHUNK_SIZE, overlap=CHUNK_OVERLAP)
    if not chunks:
        raise ValueError("No text found in this file.")
    vectors = embed_texts([c["text"] for c in chunks])
    # The file name is the document ID, so uploading the same name again replaces it.
    add_chunks(doc_id=path.name, filename=path.name, chunks=chunks, vectors=vectors)
    return {"pages": len(pages), "chunks": len(chunks)}


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/upload")
async def upload(file: UploadFile = File(...)):
    name = Path(file.filename or "").name  # drop any folder parts from the name
    suffix = Path(name).suffix.lower()
    if suffix not in SUPPORTED_EXTENSIONS:
        raise HTTPException(status_code=400, detail=f"Unsupported file type: {suffix or 'none'}")

    saved_path = UPLOAD_DIR / name
    saved_path.write_bytes(await file.read())

    try:
        # Indexing makes network calls and can be slow, so keep it off the main event loop.
        result = await run_in_threadpool(index_document, saved_path)
    except ValueError as e:
        saved_path.unlink(missing_ok=True)  # don't keep a file that could not be indexed
        raise HTTPException(status_code=400, detail=str(e))
    except PdfReadError as e:
        saved_path.unlink(missing_ok=True)
        raise HTTPException(status_code=400, detail=f"Could not read this PDF: {e}")
    except APIError as e:
        saved_path.unlink(missing_ok=True)
        raise HTTPException(status_code=502, detail=f"The AI service failed: {e}")
    except Exception:
        saved_path.unlink(missing_ok=True)
        raise  # unexpected: let FastAPI return a 500 and log the traceback

    return {"filename": name, "status": "saved", **result}


@app.post("/ask")
def ask(req: AskRequest):
    # A plain def runs in a worker thread, so the model call doesn't block the server.
    try:
        return answer_question(req.question, req.doc_id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except APIError as e:
        raise HTTPException(status_code=502, detail=f"The AI service failed: {e}")
