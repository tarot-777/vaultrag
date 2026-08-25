# VaultRAG

[![CI](https://github.com/tarot-777/vaultrag/actions/workflows/ci.yml/badge.svg)](https://github.com/tarot-777/vaultrag/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.10%2B-blue)](pyproject.toml)

**A fully local, air-gapped retrieval-augmented assistant for HIPAA and
privileged documents.** Every embedding, vector search, and generation call
runs against a local [Ollama](https://ollama.com) server on hardware you
control. No document, chunk, or question is ever sent to a third party.

```
                ┌────────────┐        ┌──────────────────┐
   documents →  │  ingest.py │ ─────► │  Chroma (on-disk) │
                └────────────┘        └──────────────────┘
                       │                       ▲
                  Ollama embeddings            │ retrieve
                       │                       │
                question → rag.py ─────────────┘
                       │
                  Ollama chat (cited answer)
                       │
                       ▼
                answer + [1][2] source citations
                       │
                       ▼
                 audit.jsonl (local, append-only)
```

Every arrow in that diagram is a local function call or a loopback HTTP
request to `127.0.0.1:11434`. None of them leave the machine.

## Why this exists

Doctors, therapists, and lawyers all sit on the same problem: their documents
are exactly the kind of thing LLMs are good at helping with — chart review,
case-file summarization, contract Q&A — and exactly the kind of thing you
cannot paste into ChatGPT without a real compliance question. Most teams
either don't use AI on this material at all, or use it quietly and hope
nobody asks. VaultRAG is the third option: keep the whole pipeline on
hardware you own so the "did this leave the building" question never comes
up. See [`docs/COMPLIANCE_NOTES.md`](docs/COMPLIANCE_NOTES.md) for exactly
what that does and doesn't cover — it's deliberately not a marketing claim.

## Quickstart

```sh
# 1. Install Ollama (https://ollama.com) and pull the two models used by default
ollama pull nomic-embed-text
ollama pull llama3.1:8b

# 2. Install VaultRAG
python -m venv .venv && source .venv/bin/activate
pip install -e .

# 3. Confirm Ollama is reachable
vaultrag doctor

# 4. Ingest a folder of documents (.txt, .md, .pdf, .docx)
vaultrag ingest ./case-files

# 5. Ask questions, with citations back to source files
vaultrag ask "What is the termination notice period in the Q3 vendor agreement?"

# 6. Review exactly what was asked and what was consulted
vaultrag audit-log
```

Everything lives under `~/.local/share/vaultrag` by default (`--state-dir` to
change it): the Chroma vector store and the audit log. Nothing else is
written anywhere.

## Estimating the value before you deploy it

```sh
python tools/roi_calculator.py --hourly-rate 275 --minutes-saved-per-doc 12 --docs-per-week 40
```

Every input is a flag (`--help` lists them) — it's a transparent, adjustable
line-item calculation (minutes saved × documents × weeks × rate), not a
model. It intentionally does not compare against a cloud subscription's
sticker price, because the number that actually matters for this audience is
the compliance risk of the alternative, which a dollar figure can't capture
honestly. See the printed disclaimer and `docs/COMPLIANCE_NOTES.md`.

## How it works

- **`vaultrag/chunking.py`** — a dependency-free recursive text splitter
  (paragraph → line → sentence → word → hard cut) with configurable overlap,
  so retrieval near a chunk boundary still has surrounding context.
- **`vaultrag/ingest.py`** — loads `.txt`/`.md` always, `.pdf`/`.docx` if the
  optional extras are installed (`pip install -e ".[pdf,docx]"`), chunks each
  file, embeds every chunk through the local Ollama server, and stores it in
  a persistent on-disk Chroma collection.
- **`vaultrag/rag.py`** — embeds the question, retrieves the top-k chunks,
  and asks the local chat model to answer *only* from those excerpts, citing
  which excerpt(s) support each claim, or saying plainly that the documents
  don't contain the answer.
- **`vaultrag/audit.py`** — every ingest and every query is appended (never
  rewritten) to a local JSONL log: timestamp, a content hash of the source
  file (not the file itself), and the question asked. `vaultrag audit-log`
  prints the full trail.
- **`vaultrag/ollama_client.py`** — the only network-capable code in the
  project, and it's ~50 lines of `requests` calls hardcoded to
  `127.0.0.1:11434`. There's no code path to anywhere else.

## Testing

```sh
pip install -e ".[dev]"
pytest
```

The test suite covers the chunker, the audit log, and the ROI calculator's
math directly (no Ollama or model weights required to run it). The
ingest/RAG/store modules are exercised by `vaultrag doctor` / `ingest` / `ask`
against a real local Ollama instance, since that's what they're for.

## Status

This is a working reference implementation, not a hardened product: there's
no multi-user access control, no encryption-at-rest layer of its own (rely on
full-disk encryption), and no automated backup of the vector store or audit
log. Those are exactly the gaps called out in
[`docs/COMPLIANCE_NOTES.md`](docs/COMPLIANCE_NOTES.md) as your responsibility
before a real deployment.

## License

MIT — see [`LICENSE`](LICENSE).
