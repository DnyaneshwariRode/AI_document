from types import SimpleNamespace

import pytest

from app.rag import embeddings


class FakeEmbeddings:
    def __init__(self):
        self.calls = []

    def create(self, model, input):
        self.calls.append(list(input))
        # Fake vector: one number, the length of the text.
        return SimpleNamespace(data=[SimpleNamespace(embedding=[float(len(t))]) for t in input])


class FakeClient:
    def __init__(self):
        self.embeddings = FakeEmbeddings()


@pytest.fixture
def fake_client(monkeypatch):
    client = FakeClient()
    monkeypatch.setattr(embeddings, "_get_client", lambda: client)
    return client


def test_returns_one_vector_per_text_in_order(fake_client):
    assert embeddings.embed_texts(["a", "bbb", "cc"]) == [[1.0], [3.0], [2.0]]


def test_empty_list_makes_no_api_call(fake_client):
    assert embeddings.embed_texts([]) == []
    assert fake_client.embeddings.calls == []


def test_large_input_is_sent_in_batches(fake_client, monkeypatch):
    monkeypatch.setattr(embeddings, "BATCH_SIZE", 2)
    vectors = embeddings.embed_texts(["one", "two", "three", "four", "five"])
    assert len(vectors) == 5
    assert [len(batch) for batch in fake_client.embeddings.calls] == [2, 2, 1]


def test_missing_key_gives_clear_error(monkeypatch):
    monkeypatch.setattr(embeddings, "_client", None)
    monkeypatch.setattr(embeddings, "LLM_API_KEY", "")
    with pytest.raises(RuntimeError, match="LLM_API_KEY"):
        embeddings.embed_texts(["hello"])


def test_wrong_number_of_vectors_raises(monkeypatch):
    class ShortEmbeddings:
        def create(self, model, input):
            return SimpleNamespace(data=[])  # API returned nothing

    class ShortClient:
        def __init__(self):
            self.embeddings = ShortEmbeddings()

    monkeypatch.setattr(embeddings, "_get_client", lambda: ShortClient())
    with pytest.raises(RuntimeError, match="Expected 1 vectors"):
        embeddings.embed_texts(["hello"])
