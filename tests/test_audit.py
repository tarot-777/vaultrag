import json

from vaultrag.audit import AuditLog, hash_source


def test_record_appends_jsonl(tmp_path):
    log = AuditLog(tmp_path / "audit.jsonl")
    log.record("query", question="what does the contract say about termination?")
    log.record("ingest", source_path="/docs/contract.pdf", chunk_count=12)

    lines = (tmp_path / "audit.jsonl").read_text().splitlines()
    assert len(lines) == 2
    first = json.loads(lines[0])
    assert first["event"] == "query"
    assert first["detail"]["question"].startswith("what does")
    assert "timestamp" in first


def test_read_all_round_trips(tmp_path):
    log = AuditLog(tmp_path / "audit.jsonl")
    log.record("ingest", source_path="a.txt")
    log.record("ingest", source_path="b.txt")

    entries = log.read_all()
    assert [e["detail"]["source_path"] for e in entries] == ["a.txt", "b.txt"]


def test_read_all_on_missing_file_is_empty(tmp_path):
    log = AuditLog(tmp_path / "does-not-exist.jsonl")
    assert log.read_all() == []


def test_hash_source_is_stable_and_content_based(tmp_path):
    file_a = tmp_path / "a.txt"
    file_b = tmp_path / "b.txt"
    file_a.write_text("identical content")
    file_b.write_text("identical content")

    assert hash_source(file_a) == hash_source(file_b)

    file_b.write_text("different content")
    assert hash_source(file_a) != hash_source(file_b)
