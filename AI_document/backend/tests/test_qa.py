from types import SimpleNamespace

import pytest

from app.rag import qa

HITS = [
    {"text": "The deadline is 1 May.", "page": 2, "filename": "terms.pdf"},
    {"text": "Late payment costs 5 percent.", "page": 4, "filename": "terms.pdf"},
]


class FakeCompletions:
    def __init__(self, reply):
        self.reply = reply
        self.calls = []

    def create(self, model, messages):
        self.calls.append({"model": model, "messages": messages})
        message = SimpleNamespace(content=self.reply)
        return SimpleNamespace(choices=[SimpleNamespace(message=message)])


@pytest.fixture
def chat(monkeypatch):
    completions = FakeCompletions("The deadline is 1 May [1].")
    client = SimpleNamespace(chat=SimpleNamespace(completions=completions))
    monkeypatch.setattr(qa, "_get_chat_client", lambda: client)
    monkeypatch.setattr(qa, "embed_texts", lambda texts: [[1.0, 0.0, 0.0] for _ in texts])
    return completions


def use_hits(monkeypatch, hits):
    monkeypatch.setattr(qa, "search", lambda vec, top_k, doc_id=None: hits)


def test_answer_uses_retrieved_excerpts(chat, monkeypatch):
    use_hits(monkeypatch, HITS)
    result = qa.answer_question("What is the deadline?")

    assert result["answer"] == "The deadline is 1 May [1]."
    user_message = chat.calls[0]["messages"][1]["content"]
    assert "The deadline is 1 May." in user_message
    assert "(terms.pdf, page 2)" in user_message
    assert "What is the deadline?" in user_message


def test_sources_are_only_the_excerpts_the_answer_cites(chat, monkeypatch):
    use_hits(monkeypatch, HITS)  # the answer cites [1] only
    assert qa.answer_question("deadline?")["sources"] == [{"filename": "terms.pdf", "page": 2}]


def test_several_citations_give_several_sources(chat, monkeypatch):
    use_hits(monkeypatch, HITS)
    chat.reply = "A deadline of 1 May [1], with a 5 percent late fee [2]."
    assert qa.answer_question("terms?")["sources"] == [
        {"filename": "terms.pdf", "page": 2},
        {"filename": "terms.pdf", "page": 4},
    ]


def test_repeated_citations_are_listed_once(chat, monkeypatch):
    repeated = [HITS[0], dict(HITS[0], text="another part of page 2")]
    use_hits(monkeypatch, repeated)
    chat.reply = "Due 1 May [1] and again [2]."
    assert qa.answer_question("deadline?")["sources"] == [{"filename": "terms.pdf", "page": 2}]


def test_answer_without_citations_has_no_sources(chat, monkeypatch):
    use_hits(monkeypatch, HITS)
    chat.reply = "I could not find that in the uploaded documents."
    assert qa.answer_question("anything?")["sources"] == []


def test_citation_outside_the_excerpts_is_ignored(chat, monkeypatch):
    use_hits(monkeypatch, HITS)
    chat.reply = "Something [9]."
    assert qa.answer_question("q?")["sources"] == []


def test_no_matches_skips_the_model(chat, monkeypatch):
    use_hits(monkeypatch, [])
    assert qa.answer_question("anything?") == {"answer": qa.NOT_FOUND, "sources": []}
    assert chat.calls == []


def test_doc_id_limits_the_search(chat, monkeypatch):
    seen = {}

    def fake_search(vec, top_k, doc_id=None):
        seen["doc_id"] = doc_id
        return HITS

    monkeypatch.setattr(qa, "search", fake_search)
    qa.answer_question("deadline?", doc_id="terms.pdf")
    assert seen["doc_id"] == "terms.pdf"


def test_prompt_tells_the_model_how_to_handle_this_document(chat, monkeypatch):
    use_hits(monkeypatch, HITS)
    qa.answer_question("What is this document about?")
    system_message = chat.calls[0]["messages"][0]["content"]
    assert "this document" in system_message
    assert "name the file" in system_message


def test_blank_question_is_rejected(chat):
    with pytest.raises(ValueError, match="empty"):
        qa.answer_question("   ")


def test_empty_model_reply_gets_a_friendly_message(chat, monkeypatch):
    chat.reply = ""
    use_hits(monkeypatch, HITS)
    result = qa.answer_question("deadline?")
    assert result == {"answer": qa.EMPTY_REPLY, "sources": []}
