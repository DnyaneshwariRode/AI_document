"""Turn text into vectors with the OpenAI embeddings API.

Owner: lead (Day 3).

Contract:
    embed_texts(texts) -> list[list[float]]   same order as the input
"""


def embed_texts(texts: list[str]) -> list[list[float]]:
    # TODO (Day 3). Settings come from app.config (OPENAI_API_KEY, OPENAI_EMBED_MODEL).
    #   from openai import OpenAI
    #   client = OpenAI(api_key=OPENAI_API_KEY)
    #   resp = client.embeddings.create(model=OPENAI_EMBED_MODEL, input=texts)
    #   return [item.embedding for item in resp.data]
    raise NotImplementedError("Day 3: embeddings")
