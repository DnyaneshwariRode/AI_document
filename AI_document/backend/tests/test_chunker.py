import pytest

from app.rag.chunker import chunk_pages


def test_short_page_becomes_one_chunk():
    chunks = chunk_pages([{"page": 1, "text": "hello"}], size=10, overlap=2)
    assert chunks == [{"page": 1, "text": "hello"}]


def test_long_page_is_split_with_overlap():
    text = "abcdefghijklmnopqrstuvwxy"  # 25 characters
    chunks = chunk_pages([{"page": 1, "text": text}], size=10, overlap=3)
    assert [c["text"] for c in chunks] == [
        "abcdefghij",  # characters 0-9
        "hijklmnopq",  # characters 7-16, so "hij" overlaps the first chunk
        "opqrstuvwx",  # characters 14-23
        "vwxy",        # characters 21-24
    ]


def test_text_of_exactly_one_chunk_has_no_extra_chunk():
    chunks = chunk_pages([{"page": 1, "text": "x" * 10}], size=10, overlap=3)
    assert len(chunks) == 1


def test_each_chunk_keeps_its_own_page_number():
    pages = [
        {"page": 1, "text": "a" * 25},
        {"page": 2, "text": "b" * 5},
    ]
    chunks = chunk_pages(pages, size=10, overlap=3)
    assert [c["page"] for c in chunks] == [1, 1, 1, 1, 2]
    assert chunks[-1] == {"page": 2, "text": "bbbbb"}  # no chunk mixes pages


def test_empty_and_blank_pages_are_skipped():
    pages = [
        {"page": 1, "text": ""},
        {"page": 2, "text": "   \n  "},
        {"page": 3, "text": "real text"},
    ]
    chunks = chunk_pages(pages, size=50, overlap=5)
    assert chunks == [{"page": 3, "text": "real text"}]


def test_no_pages_returns_no_chunks():
    assert chunk_pages([], size=10, overlap=2) == []


@pytest.mark.parametrize("size, overlap", [(0, 0), (10, 10), (10, 12), (10, -1)])
def test_bad_sizes_raise_error(size, overlap):
    with pytest.raises(ValueError):
        chunk_pages([{"page": 1, "text": "hello"}], size=size, overlap=overlap)
