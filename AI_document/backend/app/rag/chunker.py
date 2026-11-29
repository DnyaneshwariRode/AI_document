"""Split page text into overlapping chunks.

Owner: lead (Day 3).

Contract:
    chunk_pages(pages, size, overlap) -> list[dict]
    Input:  [{"page": int, "text": str}, ...]   (from extract_pages)
    Output: [{"page": int, "text": str}, ...]   one dict per chunk, page number kept

Sizes are in characters. Chunks never cross a page boundary, so each chunk
has exactly one page number. Blank chunks are skipped.
"""


def chunk_pages(pages: list[dict], size: int, overlap: int) -> list[dict]:
    if size <= 0:
        raise ValueError("size must be greater than 0")
    if overlap < 0 or overlap >= size:
        raise ValueError("overlap must be at least 0 and less than size")

    step = size - overlap  # how far the window moves each time
    chunks = []

    for page in pages:
        text = page["text"] or ""
        start = 0
        while start < len(text):
            piece = text[start : start + size]
            if piece.strip():
                chunks.append({"page": page["page"], "text": piece})
            if start + size >= len(text):
                break  # this window reached the end of the page
            start += step

    return chunks
