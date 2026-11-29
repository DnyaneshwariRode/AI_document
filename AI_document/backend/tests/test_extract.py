from pathlib import Path

import pytest
from docx import Document

from app.ingestion.extract import extract_pages


def write_pdf(path: Path, pages: list[str]) -> None:
    """Write a small valid PDF with one line of text per page (no special characters)."""
    n = len(pages)
    font_id = 3 + 2 * n
    objs = {1: b"<< /Type /Catalog /Pages 2 0 R >>"}
    kids = " ".join(f"{3 + 2 * i} 0 R" for i in range(n))
    objs[2] = f"<< /Type /Pages /Kids [{kids}] /Count {n} >>".encode()
    for i, text in enumerate(pages):
        page_id, content_id = 3 + 2 * i, 4 + 2 * i
        stream = f"BT /F1 12 Tf 20 150 Td ({text}) Tj ET".encode()
        objs[page_id] = (
            f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 300 200] "
            f"/Contents {content_id} 0 R /Resources << /Font << /F1 {font_id} 0 R >> >> >>"
        ).encode()
        objs[content_id] = b"<< /Length %d >>\nstream\n" % len(stream) + stream + b"\nendstream"
    objs[font_id] = b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>"

    out = bytearray(b"%PDF-1.4\n")
    offsets = {}
    for num in sorted(objs):
        offsets[num] = len(out)
        out += b"%d 0 obj\n" % num + objs[num] + b"\nendobj\n"
    xref_at = len(out)
    size = max(objs) + 1
    out += b"xref\n0 %d\n" % size
    out += b"0000000000 65535 f \n"
    for num in range(1, size):
        out += b"%010d 00000 n \n" % offsets[num]
    out += b"trailer\n<< /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n" % (size, xref_at)
    path.write_bytes(bytes(out))


def test_txt_is_one_page(tmp_path):
    f = tmp_path / "notes.txt"
    f.write_text("Deadline is 5 June.", encoding="utf-8")
    assert extract_pages(f) == [{"page": 1, "text": "Deadline is 5 June."}]


def test_txt_in_older_windows_encoding_still_reads(tmp_path):
    f = tmp_path / "old.txt"
    f.write_bytes("caf\xe9 price 500".encode("cp1252"))
    pages = extract_pages(f)
    assert pages[0]["page"] == 1
    assert "price 500" in pages[0]["text"]


def test_docx_paragraphs_and_tables_are_read(tmp_path):
    f = tmp_path / "contract.docx"
    doc = Document()
    doc.add_paragraph("Risk: late payment.")
    table = doc.add_table(rows=1, cols=2)
    table.rows[0].cells[0].text = "Deadline"
    table.rows[0].cells[1].text = "30 June"
    doc.save(f)

    pages = extract_pages(f)
    assert len(pages) == 1 and pages[0]["page"] == 1
    assert "Risk: late payment." in pages[0]["text"]
    assert "Deadline | 30 June" in pages[0]["text"]


def test_pdf_pages_are_numbered_from_one(tmp_path):
    f = tmp_path / "report.pdf"
    write_pdf(f, ["Conclusion one", "Deadline two"])
    pages = extract_pages(f)
    assert [p["page"] for p in pages] == [1, 2]
    assert "Conclusion one" in pages[0]["text"]
    assert "Deadline two" in pages[1]["text"]


def test_blank_document_raises_clear_error(tmp_path):
    f = tmp_path / "empty.txt"
    f.write_text("   ", encoding="utf-8")
    with pytest.raises(ValueError, match="No text found"):
        extract_pages(f)


def test_unsupported_type_raises(tmp_path):
    f = tmp_path / "photo.jpg"
    f.write_bytes(b"not really a photo")
    with pytest.raises(ValueError, match="Unsupported"):
        extract_pages(f)
