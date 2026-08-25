"""vaultrag command-line entry point."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .audit import AuditLog
from .ollama_client import OllamaClient


def _default_state_dir() -> Path:
    return Path.home() / ".local" / "share" / "vaultrag"


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="vaultrag", description=__doc__)
    parser.add_argument(
        "--state-dir",
        type=Path,
        default=_default_state_dir(),
        help="Where the vector store and audit log live (default: ~/.local/share/vaultrag)",
    )
    parser.add_argument("--embed-model", default="nomic-embed-text")
    parser.add_argument("--chat-model", default="llama3.1:8b")

    sub = parser.add_subparsers(dest="command", required=True)

    ingest_p = sub.add_parser("ingest", help="Embed and store every document in a folder")
    ingest_p.add_argument("source_dir", type=Path)
    ingest_p.add_argument("--chunk-size", type=int, default=1000)
    ingest_p.add_argument("--chunk-overlap", type=int, default=150)

    ask_p = sub.add_parser("ask", help="Ask a question against everything ingested so far")
    ask_p.add_argument("question", nargs="+")
    ask_p.add_argument("--top-k", type=int, default=5)

    sub.add_parser("doctor", help="Check that a local Ollama server is reachable")
    sub.add_parser("audit-log", help="Print the full local audit trail")

    return parser


def main(argv: list[str] | None = None) -> int:
    args = _build_parser().parse_args(argv)
    client = OllamaClient(embed_model=args.embed_model, chat_model=args.chat_model)
    audit_log = AuditLog(args.state_dir / "audit.jsonl")
    persist_dir = args.state_dir / "chroma"

    if args.command == "doctor":
        if client.is_reachable():
            print(f"OK: Ollama reachable at {client.base_url}")
            return 0
        print(
            f"FAIL: could not reach Ollama at {client.base_url}. "
            "Start it with `ollama serve` and pull models with "
            f"`ollama pull {args.embed_model}` and `ollama pull {args.chat_model}`.",
            file=sys.stderr,
        )
        return 1

    if args.command == "audit-log":
        for entry in audit_log.read_all():
            print(entry)
        return 0

    if args.command == "ingest":
        from .ingest import ingest_directory

        count = ingest_directory(
            source_dir=args.source_dir,
            persist_dir=persist_dir,
            audit_log=audit_log,
            client=client,
            chunk_size=args.chunk_size,
            chunk_overlap=args.chunk_overlap,
        )
        print(f"Ingested {count} chunks from {args.source_dir}")
        return 0

    if args.command == "ask":
        from .rag import ask

        result = ask(
            question=" ".join(args.question),
            persist_dir=persist_dir,
            audit_log=audit_log,
            client=client,
            top_k=args.top_k,
        )
        print(result.answer)
        print("\n--- sources ---")
        for i, source in enumerate(result.sources, start=1):
            print(f"[{i}] {source.metadata.get('source_path')}")
        return 0

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
