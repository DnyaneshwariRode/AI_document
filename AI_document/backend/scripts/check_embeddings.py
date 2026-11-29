"""Live check of embed_texts() with a real API call. Uses a list of texts, like the upload code.

Run from the backend folder:
    python scripts/check_embeddings.py
"""

import sys
from pathlib import Path

# Let "from app..." work when this script is run directly.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.rag.embeddings import embed_texts  # noqa: E402


def main():
    texts = [
        "The contract starts on 1 May.",
        "Payment is due in 30 days.",
        "Termination needs 60 days notice.",
    ]
    vectors = embed_texts(texts)
    print("Texts sent:", len(texts))
    print("Vectors back:", len(vectors))
    if vectors:
        print("Vector length:", len(vectors[0]))

    if len(vectors) != len(texts):
        print("MISMATCH: expected one vector per text.")
        sys.exit(1)
    print("OK: batch embedding works.")


if __name__ == "__main__":
    main()
