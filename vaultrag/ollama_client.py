"""Thin wrapper around a local Ollama server's HTTP API.

Deliberately not the `ollama` pip package: this is ~40 lines of `requests`
calls against http://127.0.0.1:11434, which keeps the dependency surface
small and makes it obvious that nothing here can reach the network beyond
localhost.
"""

from __future__ import annotations

from dataclasses import dataclass

import requests


@dataclass
class OllamaClient:
    base_url: str = "http://127.0.0.1:11434"
    embed_model: str = "nomic-embed-text"
    chat_model: str = "llama3.1:8b"
    timeout_seconds: float = 120.0

    def embed(self, text: str) -> list[float]:
        resp = requests.post(
            f"{self.base_url}/api/embeddings",
            json={"model": self.embed_model, "prompt": text},
            timeout=self.timeout_seconds,
        )
        resp.raise_for_status()
        return resp.json()["embedding"]

    def embed_many(self, texts: list[str]) -> list[list[float]]:
        return [self.embed(t) for t in texts]

    def chat(self, system: str, user: str) -> str:
        resp = requests.post(
            f"{self.base_url}/api/chat",
            json={
                "model": self.chat_model,
                "stream": False,
                "messages": [
                    {"role": "system", "content": system},
                    {"role": "user", "content": user},
                ],
            },
            timeout=self.timeout_seconds,
        )
        resp.raise_for_status()
        return resp.json()["message"]["content"]

    def is_reachable(self) -> bool:
        try:
            requests.get(f"{self.base_url}/api/tags", timeout=3.0)
            return True
        except requests.RequestException:
            return False
