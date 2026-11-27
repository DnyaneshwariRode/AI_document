"""Day 1 check: does your OpenAI key work?

Run from the backend folder:
    python scripts/smoke_test.py
"""

import sys
from pathlib import Path

# Let "from app..." work when this script is run directly.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from openai import OpenAI  # noqa: E402

from app.config import OPENAI_API_KEY, OPENAI_CHAT_MODEL, OPENAI_EMBED_MODEL  # noqa: E402


def main():
    if not OPENAI_API_KEY or OPENAI_API_KEY.startswith("sk-your-key"):
        print("OPENAI_API_KEY is missing. Put your key in backend/.env first.")
        sys.exit(1)

    client = OpenAI(api_key=OPENAI_API_KEY)

    reply = client.chat.completions.create(
        model=OPENAI_CHAT_MODEL,
        messages=[{"role": "user", "content": "Reply with one word: ready"}],
    )
    print("Chat model says:", reply.choices[0].message.content)

    emb = client.embeddings.create(model=OPENAI_EMBED_MODEL, input=["hello world"])
    print("Embedding length:", len(emb.data[0].embedding))

    print("OK: both calls worked.")


if __name__ == "__main__":
    main()
