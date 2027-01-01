import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict
from uctp.errors import _redact


class AuditLogger:
    """Structured JSON audit logger with automatic secret redaction."""

    def __init__(self, log_file: Path | str = "uctp_audit.jsonl"):
        self.log_file = Path(log_file)

    def log_event(self, event_type: str, task_id: str, payload: Dict[str, Any] | None = None) -> Dict[str, Any]:
        entry = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "event_type": event_type,
            "task_id": task_id,
            "payload": _redact(payload or {}),
        }
        with self.log_file.open("a", encoding="utf-8") as f:
            f.write(json.dumps(entry) + "\n")
        return entry
