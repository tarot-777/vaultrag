"""The retrieve-then-generate query pipeline, with source citations and an audit trail."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from .audit import AuditLog
from .ollama_client import OllamaClient
from .store import SearchResult, VectorStore

SYSTEM_PROMPT = """You are a careful research assistant answering questions using \
ONLY the excerpts provided below. If the excerpts don't contain the answer, say so \
plainly instead of guessing. Cite the excerpt number(s) you used, like [1] or [1][3], \
after any claim drawn from them."""


@dataclass
class RagAnswer:
    answer: str
    sources: list[SearchResult]


def _format_context(sources: list[SearchResult]) -> str:
    blocks = []
    for i, source in enumerate(sources, start=1):
        origin = source.metadata.get("source_path", "unknown")
        blocks.append(f"[{i}] (from {origin})\n{source.text}")
    return "\n\n".join(blocks)


def ask(
    question: str,
    persist_dir: Path,
    audit_log: AuditLog,
    client: OllamaClient | None = None,
    top_k: int = 5,
) -> RagAnswer:
    client = client or OllamaClient()
    store = VectorStore(persist_dir)

    query_embedding = client.embed(question)
    sources = store.query(query_embedding, top_k=top_k)

    context = _format_context(sources)
    user_prompt = f"Excerpts:\n\n{context}\n\nQuestion: {question}"
    answer = client.chat(system=SYSTEM_PROMPT, user=user_prompt)

    audit_log.record(
        "query",
        question=question,
        sources=[s.metadata.get("source_hash") for s in sources],
        top_k=top_k,
    )

    return RagAnswer(answer=answer, sources=sources)
