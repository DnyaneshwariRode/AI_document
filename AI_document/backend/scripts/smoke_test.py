<<<<<<< HEAD
"""Day 1 check: does your OpenAI key work?
=======
"""Day 1 check: does your Gemini key work?
>>>>>>> b62715f304e6cc178785a7dd81b743622b3b85f8

Run from the backend folder:
    python scripts/smoke_test.py
"""

import sys
from pathlib import Path

# Let "from app..." work when this script is run directly.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from openai import OpenAI  # noqa: E402

<<<<<<< HEAD
from app.config import OPENAI_API_KEY, OPENAI_CHAT_MODEL, OPENAI_EMBED_MODEL  # noqa: E402


def main():
    if not OPENAI_API_KEY or OPENAI_API_KEY.startswith("sk-your-key"):
        print("OPENAI_API_KEY is missing. Put your key in backend/.env first.")
        sys.exit(1)

    client = OpenAI(api_key=OPENAI_API_KEY)

    reply = client.chat.completions.create(
        model=OPENAI_CHAT_MODEL,
=======
from app.config import CHAT_MODEL, EMBED_MODEL, LLM_API_KEY, LLM_BASE_URL  # noqa: E402


def main():
    if not LLM_API_KEY or LLM_API_KEY.startswith("your-gemini"):
        print("LLM_API_KEY is missing. Put your key in backend/.env first.")
        sys.exit(1)

    client = OpenAI(api_key=LLM_API_KEY, base_url=LLM_BASE_URL)

    reply = client.chat.completions.create(
        model=CHAT_MODEL,
>>>>>>> b62715f304e6cc178785a7dd81b743622b3b85f8
        messages=[{"role": "user", "content": "Reply with one word: ready"}],
    )
    print("Chat model says:", reply.choices[0].message.content)

<<<<<<< HEAD
    emb = client.embeddings.create(model=OPENAI_EMBED_MODEL, input=["hello world"])
=======
    emb = client.embeddings.create(model=EMBED_MODEL, input="hello world")
>>>>>>> b62715f304e6cc178785a7dd81b743622b3b85f8
    print("Embedding length:", len(emb.data[0].embedding))

    print("OK: both calls worked.")


if __name__ == "__main__":
    main()
