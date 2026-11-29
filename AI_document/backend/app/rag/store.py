"""Vector store using Chroma (saved to backend/data/chroma).

Owner: lead (Day 3-4).

Contract:
    add_chunks(doc_id, filename, chunks, vectors)
        Save each chunk with its vector, filename and page. Replaces any earlier
        chunks for the same doc_id, so uploading the same file again is safe.
    search(query_vector, top_k, doc_id=None) -> list[dict]
        Each result: {"text": str, "page": int, "filename": str}, closest first.
    delete_document(doc_id)
        Remove all chunks for one document.
"""

import chromadb

from app.config import CHROMA_DIR

COLLECTION_NAME = "document_chunks"

_client = None


def _get_client():
    global _client
    if _client is None:
        _client = chromadb.PersistentClient(path=str(CHROMA_DIR))
    return _client


def _get_collection():
    return _get_client().get_or_create_collection(
        name=COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"},  # compare by angle, the usual choice for text
    )


def add_chunks(doc_id: str, filename: str, chunks: list[dict], vectors: list[list[float]]) -> None:
    if len(chunks) != len(vectors):
        raise ValueError(f"Got {len(chunks)} chunks but {len(vectors)} vectors")
    if not chunks:
        return

    delete_document(doc_id)  # a re-upload replaces the old chunks

    _get_collection().add(
        ids=[f"{doc_id}-{i}" for i in range(len(chunks))],
        embeddings=vectors,
        documents=[c["text"] for c in chunks],
        metadatas=[{"doc_id": doc_id, "filename": filename, "page": c["page"]} for c in chunks],
    )


def search(query_vector: list[float], top_k: int, doc_id: str | None = None) -> list[dict]:
    collection = _get_collection()
    total = collection.count()
    if total == 0:
        return []

    result = collection.query(
        query_embeddings=[query_vector],
        n_results=min(top_k, total),
        where={"doc_id": doc_id} if doc_id else None,
    )

    hits = []
    for text, meta in zip(result["documents"][0], result["metadatas"][0]):
        hits.append({"text": text, "page": meta["page"], "filename": meta["filename"]})
    return hits


def delete_document(doc_id: str) -> None:
    _get_collection().delete(where={"doc_id": doc_id})
