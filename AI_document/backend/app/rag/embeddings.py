"""Turn text into vectors with Gemini embeddings (via the OpenAI-compatible endpoint).

Owner: lead (Day 3).

Contract:
    embed_texts(texts) -> list[list[float]]   same order as the input
"""


def embed_texts(texts: list[str]) -> list[list[float]]:
    # TODO (Day 3). Settings come from app.config (LLM_API_KEY, LLM_BASE_URL, EMBED_MODEL).
    #   from openai import OpenAI
    #   client = OpenAI(api_key=LLM_API_KEY, base_url=LLM_BASE_URL)
    #   resp = client.embeddings.create(model=EMBED_MODEL, input=texts)
    #   return [item.embedding for item in resp.data]
    raise NotImplementedError("Day 3: embeddings")
