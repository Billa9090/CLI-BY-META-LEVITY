import json
from uctp.observability import AuditLogger


def test_audit_logger_redacts_secrets(tmp_path):
    log_path = tmp_path / "audit.jsonl"
    logger = AuditLogger(log_path)
    entry = logger.log_event(
        "task_started",
        "t-99",
        {"url": "https://example.com", "api_key": "secret-123", "password": "pw"},
    )
    assert entry["payload"]["api_key"] == "[REDACTED]"
    assert entry["payload"]["password"] == "[REDACTED]"
    assert entry["payload"]["url"] == "https://example.com"

    lines = log_path.read_text(encoding="utf-8").strip().splitlines()
    assert len(lines) == 1
    assert json.loads(lines[0])["task_id"] == "t-99"
