import httpx
from fastapi.testclient import TestClient
from openai import APIConnectionError

from app import main


def test_ask_returns_answer_and_sources(monkeypatch):
    monkeypatch.setattr(
        main, "answer_question",
        lambda question, doc_id=None: {"answer": "1 May [1].", "sources": [{"filename": "terms.pdf", "page": 2}]},
    )
    response = TestClient(main.app).post("/ask", json={"question": "deadline?"})
    assert response.status_code == 200
    assert response.json()["answer"] == "1 May [1]."
    assert response.json()["sources"] == [{"filename": "terms.pdf", "page": 2}]


def test_ask_passes_doc_id_through(monkeypatch):
    seen = {}

    def fake(question, doc_id=None):
        seen.update(question=question, doc_id=doc_id)
        return {"answer": "", "sources": []}

    monkeypatch.setattr(main, "answer_question", fake)
    TestClient(main.app).post("/ask", json={"question": "q", "doc_id": "terms.pdf"})
    assert seen == {"question": "q", "doc_id": "terms.pdf"}


def test_empty_question_returns_400():
    response = TestClient(main.app).post("/ask", json={"question": "   "})
    assert response.status_code == 400


def test_ai_service_error_returns_502(monkeypatch):
    def broken(question, doc_id=None):
        raise APIConnectionError(request=httpx.Request("POST", "https://example.com/chat"))

    monkeypatch.setattr(main, "answer_question", broken)
    response = TestClient(main.app).post("/ask", json={"question": "deadline?"})
    assert response.status_code == 502
