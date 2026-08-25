"""Loads documents from a folder, chunks them, embeds them, and stores them locally."""

from __future__ import annotations

from pathlib import Path

from .audit import AuditLog, hash_source
from .chunking import chunk_text
from .ollama_client import OllamaClient
from .store import VectorStore

_TEXT_SUFFIXES = {".txt", ".md"}


def _load_text(path: Path) -> str:
    suffix = path.suffix.lower()
    if suffix in _TEXT_SUFFIXES:
        return path.read_text(encoding="utf-8", errors="replace")
    if suffix == ".pdf":
        try:
            from pypdf import PdfReader
        except ImportError as exc:
            raise RuntimeError(
                "Reading .pdf files requires the optional 'pypdf' dependency: "
                "pip install vaultrag[pdf]"
            ) from exc
        reader = PdfReader(str(path))
        return "\n\n".join(page.extract_text() or "" for page in reader.pages)
    if suffix == ".docx":
        try:
            import docx
        except ImportError as exc:
            raise RuntimeError(
                "Reading .docx files requires the optional 'python-docx' dependency: "
                "pip install vaultrag[docx]"
            ) from exc
        document = docx.Document(str(path))
        return "\n\n".join(p.text for p in document.paragraphs)
    raise ValueError(f"Unsupported file type: {path.suffix}")


def iter_documents(source_dir: Path):
    for path in sorted(source_dir.rglob("*")):
        if path.is_file() and path.suffix.lower() in _TEXT_SUFFIXES | {".pdf", ".docx"}:
            yield path


def ingest_directory(
    source_dir: Path,
    persist_dir: Path,
    audit_log: AuditLog,
    client: OllamaClient | None = None,
    chunk_size: int = 1000,
    chunk_overlap: int = 150,
) -> int:
    """Ingests every supported file under source_dir. Returns the chunk count added."""
    client = client or OllamaClient()
    store = VectorStore(persist_dir)

    total_chunks = 0
    for path in iter_documents(source_dir):
        source_hash = hash_source(path)
        text = _load_text(path)
        chunks = chunk_text(text, chunk_size=chunk_size, chunk_overlap=chunk_overlap)
        if not chunks:
            continue

        embeddings = client.embed_many([c.text for c in chunks])
        ids = [f"{source_hash}:{c.index}" for c in chunks]
        metadatas = [
            {
                "source_path": str(path),
                "source_hash": source_hash,
                "chunk_index": c.index,
            }
            for c in chunks
        ]
        store.add(
            ids=ids,
            embeddings=embeddings,
            documents=[c.text for c in chunks],
            metadatas=metadatas,
        )

        audit_log.record(
            "ingest",
            source_path=str(path),
            source_hash=source_hash,
            chunk_count=len(chunks),
        )
        total_chunks += len(chunks)

    return total_chunks
