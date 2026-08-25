from vaultrag.chunking import chunk_text


def test_empty_text_returns_no_chunks():
    assert chunk_text("") == []
    assert chunk_text("   \n  ") == []


def test_short_text_returns_single_chunk():
    chunks = chunk_text("hello world", chunk_size=1000, chunk_overlap=100)
    assert len(chunks) == 1
    assert chunks[0].text == "hello world"


def test_long_text_is_split_into_multiple_chunks():
    paragraph = "Sentence one. Sentence two. Sentence three. " * 50
    chunks = chunk_text(paragraph, chunk_size=200, chunk_overlap=20)
    assert len(chunks) > 1
    for chunk in chunks:
        assert len(chunk.text) <= 200 + 20  # overlap carry can push slightly over


def test_chunk_overlap_must_be_smaller_than_chunk_size():
    import pytest

    with pytest.raises(ValueError):
        chunk_text("some text", chunk_size=100, chunk_overlap=100)


def test_paragraph_boundaries_are_preferred():
    # The split should happen at the paragraph break, not mid-run of a's or
    # b's. The last chunk_overlap characters of the 'a' run are intentionally
    # carried into the next chunk (that's what overlap is for), but the split
    # point itself must land on "\n\n", giving exactly two chunks whose tail
    # ends are pure 'a' and pure 'b' respectively.
    text = ("a" * 400) + "\n\n" + ("b" * 400)
    chunks = chunk_text(text, chunk_size=450, chunk_overlap=10)
    assert len(chunks) == 2
    assert chunks[0].text.endswith("a" * 50)
    assert chunks[1].text.endswith("b" * 50)
