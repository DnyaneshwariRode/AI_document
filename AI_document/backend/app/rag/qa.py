"""Question answering: retrieve chunks, then ask the LLM.

Owner: lead (Day 4).

Contract:
    answer_question(question, doc_id=None) -> dict
    Returns {"answer": str, "sources": [{"filename": str, "page": int}]}
    sources lists the excerpts the model was given, without repeats.
    Raises ValueError if the question is empty.
"""

from openai import OpenAI

from app.config import CHAT_MODEL, LLM_API_KEY, LLM_BASE_URL, TOP_K
from app.rag.embeddings import embed_texts
from app.rag.store import search

SYSTEM_PROMPT = (
    "You answer questions about the user's documents. "
    "Use only the excerpts provided. If the answer is not in them, say that you could not find it "
    "in the uploaded documents. Keep answers short and plain. "
    "Cite excerpts by their number in brackets, like [1]."
)

NOT_FOUND = "I could not find anything about that in the uploaded documents."
EMPTY_REPLY = "The AI service returned no answer. Please try again."

_client = None


def _get_chat_client() -> OpenAI:
    global _client
    if _client is None:
        if not LLM_API_KEY:
            raise RuntimeError("LLM_API_KEY is not set. Add it to backend/.env.")
        _client = OpenAI(api_key=LLM_API_KEY, base_url=LLM_BASE_URL)
    return _client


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

    sources = []
    for h in hits:
        source = {"filename": h["filename"], "page": h["page"]}
        if source not in sources:
            sources.append(source)
    return {"answer": answer, "sources": sources}
