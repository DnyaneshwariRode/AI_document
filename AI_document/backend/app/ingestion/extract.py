"""Text extraction for uploaded files.

Owner: friend (Day 2). Do not change the contract below without telling the lead.

Contract:
    extract_pages(path) -> list[dict]
    Each item is {"page": int, "text": str}. Pages start at 1.
    TXT and DOCX have no real pages, so the whole file is page 1.
    Raises ValueError if the file type is unsupported or no text is found.
"""

from pathlib import Path

from docx import Document
from pypdf import PdfReader

SUPPORTED_EXTENSIONS = {".pdf", ".docx", ".txt"}


def extract_pages(path: Path) -> list[dict]:
    path = Path(path)
    suffix = path.suffix.lower()

    if suffix == ".pdf":
        pages = _extract_pdf(path)
    elif suffix == ".docx":
        pages = _extract_docx(path)
    elif suffix == ".txt":
        pages = _extract_txt(path)
    else:
        raise ValueError(f"Unsupported file type: {suffix or 'none'}")

    if not any(p["text"].strip() for p in pages):
        raise ValueError("No text found in this file. If it is a scanned PDF, it needs OCR first.")
    return pages


def _extract_txt(path: Path) -> list[dict]:
    raw = path.read_bytes()
    try:
        text = raw.decode("utf-8-sig")  # UTF-8, with or without a BOM
    except UnicodeDecodeError:
        text = raw.decode("cp1252", errors="replace")  # common for older Windows files
    return [{"page": 1, "text": text}]


def _extract_pdf(path: Path) -> list[dict]:
    reader = PdfReader(path)
    pages = []
    for number, page in enumerate(reader.pages, start=1):
        pages.append({"page": number, "text": page.extract_text() or ""})
    return pages


def _extract_docx(path: Path) -> list[dict]:
    doc = Document(path)
    lines = [p.text for p in doc.paragraphs]
    # Tables are added after the paragraphs, so their position in the text may differ from the file.
    for table in doc.tables:
        for row in table.rows:
            lines.append(" | ".join(cell.text.strip() for cell in row.cells))
    return [{"page": 1, "text": "\n".join(lines)}]
