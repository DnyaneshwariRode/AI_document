import chromadb
import pytest

from app.rag import store


@pytest.fixture(autouse=True)
def temp_chroma(tmp_path, monkeypatch):
    # Each test gets its own empty database in a temporary folder.
    client = chromadb.PersistentClient(path=str(tmp_path / "chroma"))
    monkeypatch.setattr(store, "_get_client", lambda: client)
    return client


def chunks_for(*texts_and_pages):
    return [{"page": page, "text": text} for text, page in texts_and_pages]


def test_saved_chunk_comes_back_with_text_page_and_filename():
    store.add_chunks(
        "doc1", "contract.pdf",
        chunks_for(("contract starts 1 May", 1), ("payment due in 30 days", 2)),
        [[1.0, 0.0, 0.0], [0.0, 1.0, 0.0]],
    )
    hits = store.search([0.9, 0.1, 0.0], top_k=1)
    assert hits == [{"text": "contract starts 1 May", "page": 1, "filename": "contract.pdf"}]


def test_search_can_be_limited_to_one_document():
    store.add_chunks("doc1", "a.pdf", chunks_for(("from doc one", 1)), [[1.0, 0.0, 0.0]])
    store.add_chunks("doc2", "b.pdf", chunks_for(("from doc two", 4)), [[1.0, 0.0, 0.0]])
    hits = store.search([1.0, 0.0, 0.0], top_k=5, doc_id="doc2")
    assert [h["text"] for h in hits] == ["from doc two"]
    assert hits[0]["filename"] == "b.pdf"


def test_uploading_same_document_again_replaces_old_chunks():
    store.add_chunks(
        "doc1", "a.pdf",
        chunks_for(("old one", 1), ("old two", 2), ("old three", 3)),
        [[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]],
    )
    store.add_chunks("doc1", "a.pdf", chunks_for(("new only", 1)), [[1.0, 0.0, 0.0]])
    assert store._get_collection().count() == 1
    assert [h["text"] for h in store.search([1.0, 0.0, 0.0], top_k=5)] == ["new only"]


def test_delete_document_removes_its_chunks():
    store.add_chunks("doc1", "a.pdf", chunks_for(("gone soon", 1)), [[1.0, 0.0, 0.0]])
    store.delete_document("doc1")
    assert store.search([1.0, 0.0, 0.0], top_k=5) == []


def test_search_on_empty_store_returns_nothing():
    assert store.search([1.0, 0.0, 0.0], top_k=5) == []


def test_top_k_larger_than_stored_count_returns_everything():
    store.add_chunks(
        "doc1", "a.pdf",
        chunks_for(("one", 1), ("two", 2)),
        [[1.0, 0.0, 0.0], [0.0, 1.0, 0.0]],
    )
    assert len(store.search([1.0, 0.0, 0.0], top_k=10)) == 2


def test_mismatched_chunks_and_vectors_raise_error():
    with pytest.raises(ValueError):
        store.add_chunks("doc1", "a.pdf", chunks_for(("one", 1), ("two", 2)), [[1.0, 0.0, 0.0]])
