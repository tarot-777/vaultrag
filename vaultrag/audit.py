"""Local, append-only audit log.

Every ingest and every query is recorded to a JSONL file on disk so a
practice can show, after the fact, exactly what was asked, what documents
were consulted, and when — without that record ever leaving the machine.
This is evidence you can hand to a compliance officer; it is not itself a
compliance program (see docs/COMPLIANCE_NOTES.md).
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any


def hash_source(path: Path) -> str:
    """Stable content hash used to reference a document without storing it."""
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        for block in iter(lambda: fh.read(65536), b""):
            digest.update(block)
    return digest.hexdigest()[:16]


@dataclass(frozen=True)
class AuditEvent:
    timestamp: str
    event: str
    detail: dict[str, Any]


class AuditLog:
    """Appends one JSON object per line to `path`. Never truncates or rewrites."""

    def __init__(self, path: Path):
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def record(self, event: str, **detail: Any) -> AuditEvent:
        from datetime import datetime, timezone

        entry = AuditEvent(
            timestamp=datetime.now(timezone.utc).isoformat(),
            event=event,
            detail=detail,
        )
        with self.path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(asdict(entry), sort_keys=True) + "\n")
        return entry

    def read_all(self) -> list[dict[str, Any]]:
        if not self.path.exists():
            return []
        with self.path.open("r", encoding="utf-8") as fh:
            return [json.loads(line) for line in fh if line.strip()]
