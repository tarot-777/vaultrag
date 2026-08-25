# Contributing

## Development

```sh
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev,pdf,docx]"
pytest
```

CI (`.github/workflows/ci.yml`) runs the same `pytest` suite on Python 3.10
and 3.12. It does not require a running Ollama server — the unit tests cover
`chunking.py`, `audit.py`, and the ROI calculator directly and don't touch
the network or a model.

If you're changing `ingest.py`, `rag.py`, or `store.py`, verify against a
real local Ollama instance before opening a PR — those modules only get
exercised end to end that way, not by CI:

```sh
ollama serve &
ollama pull nomic-embed-text && ollama pull llama3.1:8b
vaultrag doctor
vaultrag ingest ./some-test-folder
vaultrag ask "..."
```

## Scope

- Keep the only network-capable code confined to `ollama_client.py`
  (loopback only, `127.0.0.1:11434` by default) — nothing else should reach
  the network.
- Keep the audit log append-only. Never rewrite or truncate `audit.jsonl`
  from code; that log is meant to be evidence.
- New document types go in `ingest.py`'s `_load_text`, gated behind an
  optional dependency in `pyproject.toml`'s `[project.optional-dependencies]`
  the same way `.pdf`/`.docx` are, so the base install stays lean.
- If a change affects what the tool does or doesn't guarantee for regulated
  users, update `docs/COMPLIANCE_NOTES.md` in the same PR — don't let the
  docs drift from the code's actual behavior.

## Commit notes

Say what changed and how you verified it (`pytest` output, or a real
`vaultrag ingest`/`ask` run if you touched the Ollama-facing modules).
