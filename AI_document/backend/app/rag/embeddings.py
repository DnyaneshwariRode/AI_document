"""Turn text into vectors with Gemini embeddings (via the OpenAI-compatible endpoint).

Owner: lead (Day 3).

Contract:
    embed_texts(texts) -> list[list[float]]   same order as the input
"""

from openai import OpenAI

from app.config import EMBED_MODEL, LLM_API_KEY, LLM_BASE_URL

# Texts per API request. If the API rejects large requests, lower this number.
BATCH_SIZE = 64

_client = None


def _get_client() -> OpenAI:
    global _client
    if _client is None:
        if not LLM_API_KEY:
            raise RuntimeError("LLM_API_KEY is not set. Add it to backend/.env.")
        _client = OpenAI(api_key=LLM_API_KEY, base_url=LLM_BASE_URL)
    return _client


def embed_texts(texts: list[str]) -> list[list[float]]:
    if not texts:
        return []

    client = _get_client()
    vectors: list[list[float]] = []

    for start in range(0, len(texts), BATCH_SIZE):
        batch = texts[start : start + BATCH_SIZE]
        resp = client.embeddings.create(model=EMBED_MODEL, input=batch)
        vectors.extend(item.embedding for item in resp.data)

    if len(vectors) != len(texts):
        raise RuntimeError(f"Expected {len(texts)} vectors, got {len(vectors)}")
    return vectors
