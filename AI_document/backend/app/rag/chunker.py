"""Split page text into overlapping chunks.

Owner: lead (Day 3).

Contract:
    chunk_pages(pages, size, overlap) -> list[dict]
    Input:  [{"page": int, "text": str}, ...]   (from extract_pages)
    Output: [{"page": int, "text": str}, ...]   one dict per chunk, page number kept
"""


def chunk_pages(pages: list[dict], size: int, overlap: int) -> list[dict]:
    # TODO (Day 3): for each page, slide a window of `size` characters forward
    # by (size - overlap) characters. Keep the page number on every chunk.
    raise NotImplementedError("Day 3: chunking")
