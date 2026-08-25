# Compliance notes

**This is engineering documentation, not legal advice.** Talk to your compliance
officer or counsel before relying on VaultRAG (or anything else) for regulated
work. This document exists so that conversation starts from an accurate
description of what the tool actually does.

## What "local" actually buys you

VaultRAG's entire pipeline — embedding, vector search, and generation — runs
against a local Ollama server on hardware you control. No document text,
chunk, embedding, or question ever leaves the machine over a network call.
Concretely, that means:

- **No third party receives the content.** Most cloud AI terms of service
  require a signed Business Associate Agreement (BAA) before PHI can be sent
  to them at all, and many consumer-tier AI products either don't offer one or
  explicitly prohibit PHI. Running locally sidesteps the question — there's no
  vendor in the data path for VaultRAG's own processing to have that
  conversation with.
- **No voluntary disclosure to a third party.** Attorney-client privilege can
  be waived by voluntarily sharing privileged material with an outside party
  that isn't bound by the privilege. Several bar associations have flagged
  pasting client material into consumer chatbots as a live risk for exactly
  this reason. A local model that never transmits the text isn't "sharing"
  it with anyone.

## What it does not buy you

Local processing removes *one* risk vector. It does not, by itself, make a
deployment HIPAA-compliant or eliminate privilege risk:

- **The Security Rule is broader than "don't call an API."** HIPAA's
  administrative, physical, and technical safeguards cover things VaultRAG
  doesn't touch: workstation access control, disk encryption at rest, backup
  and disaster recovery, workforce training, breach notification procedures,
  and a signed BAA with *every* vendor in your stack — including whoever
  hosts the machine, if it isn't sitting in your own office.
- **The audit log is evidence, not a control.** `vaultrag audit-log` gives you
  a timestamped, content-hashed record of what was asked and which documents
  were consulted. That's useful for demonstrating due diligence after the
  fact. It is not access control, encryption, or a retention policy — build
  those around it.
- **Privilege can still be waived other ways.** Sharing an answer generated
  by VaultRAG with someone outside the privilege relationship waives privilege
  on that content the same as it always would. The tool only addresses
  whether *asking the question* constitutes disclosure.
- **Model output is not verified fact.** VaultRAG's system prompt instructs
  the model to answer only from the retrieved excerpts and to cite them, and
  to say so when the excerpts don't contain an answer. That materially
  reduces fabrication risk compared to an uncited answer, but a human still
  needs to check the citation actually supports the claim before it goes in
  a chart or a filing.

## Recommended baseline if you deploy this for real work

1. Full-disk encryption on the machine running Ollama and the vector store.
2. OS-level user isolation — don't run this under a shared account.
3. Back up `~/.local/share/vaultrag` (or wherever `--state-dir` points) under
   the same retention policy as the source documents themselves.
4. Treat the audit log (`audit.jsonl`) as a compliance record: back it up,
   don't edit it by hand, and review it periodically.
5. Have counsel or your compliance officer sign off on the specific
   deployment (hardware, network segmentation, who has physical/remote
   access) — not just the software.
