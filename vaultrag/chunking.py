"""Splits document text into overlapping chunks for embedding.

No external dependencies: this is a small recursive splitter that prefers to
break on paragraph, then line, then sentence, then word boundaries before
falling back to a hard character cut. Overlap keeps context from being
severed exactly at a chunk boundary.
"""

from __future__ import annotations

from dataclasses import dataclass

_SEPARATORS = ["\n\n", "\n", ". ", " ", ""]


@dataclass(frozen=True)
class Chunk:
    text: str
    index: int
    start_char: int
    end_char: int


def _split_on(text: str, separator: str) -> list[str]:
    if separator == "":
        return list(text)
    return text.split(separator)


def _recursive_split(text: str, separators: list[str], chunk_size: int) -> list[str]:
    if len(text) <= chunk_size:
        return [text] if text else []

    separator, *rest = separators
    pieces = _split_on(text, separator)

    if len(pieces) == 1:
        if not rest:
            return [text[i : i + chunk_size] for i in range(0, len(text), chunk_size)]
        return _recursive_split(text, rest, chunk_size)

    joiner = separator
    merged: list[str] = []
    buffer = ""
    for piece in pieces:
        candidate = buffer + joiner + piece if buffer else piece
        if len(candidate) <= chunk_size:
            buffer = candidate
            continue
        if buffer:
            merged.append(buffer)
        if len(piece) > chunk_size:
            merged.extend(_recursive_split(piece, rest, chunk_size))
            buffer = ""
        else:
            buffer = piece
    if buffer:
        merged.append(buffer)
    return merged


def chunk_text(text: str, chunk_size: int = 1000, chunk_overlap: int = 150) -> list[Chunk]:
    """Split `text` into overlapping Chunk objects.

    chunk_overlap is expressed in characters and is re-appended from the tail
    of the previous piece, so retrieval near a boundary still has context
    from just before it.
    """
    if chunk_overlap >= chunk_size:
        raise ValueError("chunk_overlap must be smaller than chunk_size")
    if not text.strip():
        return []

    pieces = _recursive_split(text, _SEPARATORS, chunk_size)

    chunks: list[Chunk] = []
    cursor = 0
    carry = ""
    for index, piece in enumerate(pieces):
        body = (carry + piece) if carry else piece
        start = text.find(piece, cursor)
        if start == -1:
            start = cursor
        end = start + len(piece)
        chunks.append(Chunk(text=body, index=index, start_char=start, end_char=end))
        carry = piece[-chunk_overlap:] if len(piece) > chunk_overlap else piece
        cursor = end

    return chunks
