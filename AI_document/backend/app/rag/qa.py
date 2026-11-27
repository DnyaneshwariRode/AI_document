"""Question answering: retrieve chunks, then ask the LLM.

Owner: lead (Day 4).

Contract:
    answer_question(question, doc_id=None) -> dict
    Returns {"answer": str, "sources": [{"filename": str, "page": int}]}

Prompt rule to start with: answer only from the context; say so if the answer is not there.
"""


def answer_question(question: str, doc_id: str | None = None) -> dict:
    # TODO (Day 4):
    #   1. embed the question (embeddings.embed_texts)
    #   2. search the store (store.search with TOP_K)
    #   3. build a prompt with the chunks and the question
    #   4. call the chat model and return the answer and sources
    raise NotImplementedError("Day 4: retrieve and answer")
