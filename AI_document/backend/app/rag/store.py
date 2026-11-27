"""Vector store using Chroma (saved to backend/data/chroma).

Owner: lead (Day 3-4).

Contract:
    add_chunks(doc_id, filename, chunks, vectors)
        Save each chunk with its vector, filename and page.
    search(query_vector, top_k, doc_id=None) -> list[dict]
        Each result: {"text": str, "page": int, "filename": str}
"""


def add_chunks(doc_id: str, filename: str, chunks: list[dict], vectors: list[list[float]]) -> None:
    # TODO (Day 3): use chromadb.PersistentClient(path=CHROMA_DIR)
    raise NotImplementedError("Day 3: store chunks in Chroma")


def search(query_vector: list[float], top_k: int, doc_id: str | None = None) -> list[dict]:
    # TODO (Day 4): query the collection, filter by doc_id if given
    raise NotImplementedError("Day 4: search Chroma")
