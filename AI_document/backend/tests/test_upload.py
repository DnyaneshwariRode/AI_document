import httpx
import pytest
from fastapi.testclient import TestClient
from openai import APIConnectionError

from app import main


@pytest.fixture
def setup(tmp_path, monkeypatch):
    uploads = tmp_path / "uploads"
    uploads.mkdir()
    stored = {}

    monkeypatch.setattr(main, "UPLOAD_DIR", uploads)
    monkeypatch.setattr(main, "embed_texts", lambda texts: [[1.0, 0.0] for _ in texts])

    def fake_add(doc_id, filename, chunks, vectors):
        stored.update(doc_id=doc_id, chunks=chunks, vectors=vectors)

    monkeypatch.setattr(main, "add_chunks", fake_add)
    return TestClient(main.app), uploads, stored


def test_txt_upload_is_extracted_chunked_and_stored(setup):
    client, uploads, stored = setup
    text = "Payment is due in 30 days. " * 20
    response = client.post("/upload", files={"file": ("terms.txt", text, "text/plain")})

    assert response.status_code == 200
    body = response.json()
    assert body["filename"] == "terms.txt"
    assert body["status"] == "saved"
    assert body["pages"] == 1
    assert body["chunks"] >= 1
    assert stored["doc_id"] == "terms.txt"
    assert len(stored["vectors"]) == len(stored["chunks"]) == body["chunks"]
    assert (uploads / "terms.txt").exists()


def test_unsupported_type_is_rejected_and_not_kept(setup):
    client, uploads, stored = setup
    response = client.post("/upload", files={"file": ("photo.jpg", b"not a photo", "image/jpeg")})
    assert response.status_code == 400
    assert not (uploads / "photo.jpg").exists()
    assert stored == {}


def test_blank_file_is_rejected_and_not_kept(setup):
    client, uploads, stored = setup
    response = client.post("/upload", files={"file": ("blank.txt", "   ", "text/plain")})
    assert response.status_code == 400
    assert "No text found" in response.json()["detail"]
    assert not (uploads / "blank.txt").exists()
    assert stored == {}


def test_ai_service_error_returns_502_and_keeps_nothing(setup, monkeypatch):
    client, uploads, stored = setup

    def broken(texts):
        raise APIConnectionError(request=httpx.Request("POST", "https://example.com/embeddings"))

    monkeypatch.setattr(main, "embed_texts", broken)
    response = client.post("/upload", files={"file": ("terms.txt", "some text", "text/plain")})
    assert response.status_code == 502
    assert not (uploads / "terms.txt").exists()
    assert stored == {}
