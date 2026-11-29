"""Question answering: retrieve chunks, then ask the LLM.

Owner: lead (Day 4).

Contract:
    answer_question(question, doc_id=None) -> dict
    Returns {"answer": str, "sources": [{"filename": str, "page": int}]}
    sources lists only the excerpts the answer cites, in the order cited, without repeats.
    Raises ValueError if the question is empty.
"""

import re

from openai import OpenAI

from app.config import CHAT_MODEL, LLM_API_KEY, LLM_BASE_URL, TOP_K
from app.rag.embeddings import embed_texts
from app.rag.store import search

SYSTEM_PROMPT = (
    "You answer questions about the user's documents. "
    "Use only the excerpts provided. If the answer is not in them, say that you could not find it "
    "in the uploaded documents. "
    "If the question says 'this document' or 'the document' without naming one, describe what the "
    "excerpts are about and name the file they come from. "
    "Keep answers short and plain. "
    "Cite each excerpt you use by its number in brackets, like [1]."
)

NOT_FOUND = "I could not find anything about that in the uploaded documents."
EMPTY_REPLY = "The AI service returned no answer. Please try again."

CITATION = re.compile(r"\[(\d+)\]")

_client = None


def _get_chat_client() -> OpenAI:
    global _client
    if _client is None:
        if not LLM_API_KEY:
            raise RuntimeError("LLM_API_KEY is not set. Add it to backend/.env.")
        _client = OpenAI(api_key=LLM_API_KEY, base_url=LLM_BASE_URL)
    return _client


def _cited_sources(answer: str, hits: list[dict]) -> list[dict]:
    """Return the excerpts the answer cites, in the order they are cited, without repeats."""
    sources = []
    for match in CITATION.finditer(answer):
        number = int(match.group(1))
        if 1 <= number <= len(hits):
            hit = hits[number - 1]
            source = {"filename": hit["filename"], "page": hit["page"]}
            if source not in sources:
                sources.append(source)
    return sources


def answer_question(question: str, doc_id: str | None = None) -> dict:
    question = question.strip()
    if not question:
        raise ValueError("The question is empty.")

    query_vector = embed_texts([question])[0]
    hits = search(query_vector, TOP_K, doc_id=doc_id)
    if not hits:
        return {"answer": NOT_FOUND, "sources": []}

    excerpts = "\n\n".join(
        f"[{i}] ({h['filename']}, page {h['page']})\n{h['text']}"
        for i, h in enumerate(hits, start=1)
    )
    user_message = f"Excerpts:\n\n{excerpts}\n\nQuestion: {question}"

    reply = _get_chat_client().chat.completions.create(
        model=CHAT_MODEL,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_message},
        ],
    )
    answer = (reply.choices[0].message.content or "").strip() or EMPTY_REPLY
    return {"answer": answer, "sources": _cited_sources(answer, hits)}
