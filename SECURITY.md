# Security Policy

VaultRAG's entire value proposition is "nothing leaves the machine." A bug
that causes it to make an unexpected network call, log document content
somewhere it shouldn't, or weaken the audit trail is a security issue,
regardless of how minor it looks otherwise — please report those privately.

## Reporting

Use GitHub's private vulnerability reporting for this repository
(**Security → Report a vulnerability** in the repo's sidebar) rather than a
public issue, especially for anything involving unexpected network egress
or audit-log integrity.

## Scope

In scope: any code path outside `vaultrag/ollama_client.py` that makes a
network call, any way `vaultrag/audit.py`'s log could be silently skipped or
rewritten, and any way ingested document content could end up somewhere
other than the local Chroma store and the local audit log.

Out of scope: the underlying security of Ollama, Chroma, or the OS/disk the
tool runs on — see `docs/COMPLIANCE_NOTES.md` for what you're responsible
for at the deployment layer.
