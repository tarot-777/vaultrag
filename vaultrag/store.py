"""Local, on-disk vector store (Chroma's persistent client — no server, no network)."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass
class SearchResult:
    text: str
    metadata: dict[str, Any]
    distance: float


class VectorStore:
    def __init__(self, persist_dir: Path, collection_name: str = "vaultrag"):
        import chromadb  # imported lazily so chunking/audit/cli --help work without it

        self._client = chromadb.PersistentClient(path=str(persist_dir))
        self._collection = self._client.get_or_create_collection(collection_name)

    def add(
        self,
        ids: list[str],
        embeddings: list[list[float]],
        documents: list[str],
        metadatas: list[dict[str, Any]],
    ) -> None:
        self._collection.upsert(
            ids=ids, embeddings=embeddings, documents=documents, metadatas=metadatas
        )

    def query(self, embedding: list[float], top_k: int = 5) -> list[SearchResult]:
        result = self._collection.query(query_embeddings=[embedding], n_results=top_k)
        documents = result.get("documents", [[]])[0]
        metadatas = result.get("metadatas", [[]])[0]
        distances = result.get("distances", [[]])[0]
        return [
            SearchResult(text=doc, metadata=meta, distance=dist)
            for doc, meta, dist in zip(documents, metadatas, distances)
        ]

    def count(self) -> int:
        return self._collection.count()
