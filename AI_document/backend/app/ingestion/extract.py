"""Text extraction for uploaded files.

Owner: friend (Day 2). Do not change the contract below without telling the lead.

Contract:
    extract_pages(path) -> list[dict]
    Each item is {"page": int, "text": str}. Pages start at 1.
    TXT and DOCX have no real pages, so the whole file is page 1.
"""

from pathlib import Path

SUPPORTED_EXTENSIONS = {".pdf", ".docx", ".txt"}


def extract_pages(path: Path) -> list[dict]:
    suffix = path.suffix.lower()
    if suffix == ".txt":
        return _extract_txt(path)
    if suffix == ".pdf":
        return _extract_pdf(path)
    if suffix == ".docx":
        return _extract_docx(path)
    raise ValueError(f"Unsupported file type: {suffix}")


def _extract_txt(path: Path) -> list[dict]:
    text = path.read_text(encoding="utf-8", errors="ignore")
    return [{"page": 1, "text": text}]


def _extract_pdf(path: Path) -> list[dict]:
    # TODO (Day 2): use pypdf.
    #   from pypdf import PdfReader
    #   reader = PdfReader(path)
    #   return [{"page": i + 1, "text": p.extract_text() or ""}
    #           for i, p in enumerate(reader.pages)]
    # Also warn if most pages come back empty: the PDF is probably a scan.
    raise NotImplementedError("Day 2: PDF extraction")


def _extract_docx(path: Path) -> list[dict]:
    # TODO (Day 2): use python-docx.
    #   from docx import Document
    #   doc = Document(path)
    #   text = "\n".join(p.text for p in doc.paragraphs)
    #   return [{"page": 1, "text": text}]
    raise NotImplementedError("Day 2: DOCX extraction")
