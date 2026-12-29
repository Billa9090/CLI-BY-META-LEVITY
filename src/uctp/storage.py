import sqlite3
from pathlib import Path

_BLOCKED_PARTS = ("password", "secret", "token", "cookie", "credential", "auth")


def _check_safe_metadata(metadata: dict) -> None:
    for key in metadata:
        lowered = str(key).lower()
        if any(part in lowered for part in _BLOCKED_PARTS):
            raise ValueError(f"Secret-like metadata key is not allowed: {key}")


class MetadataStore:
    def __init__(self, path: str | Path = "uctp_metadata.db"):
        self.path = str(path)
        with sqlite3.connect(self.path) as conn:
            conn.execute(
                "CREATE TABLE IF NOT EXISTS task_metadata "
                "(task_id TEXT PRIMARY KEY, metadata_json TEXT NOT NULL)"
            )

    def save_metadata(self, task_id: str, metadata: dict) -> None:
        import json
        _check_safe_metadata(metadata)
        with sqlite3.connect(self.path) as conn:
            conn.execute(
                "INSERT OR REPLACE INTO task_metadata(task_id, metadata_json) VALUES (?, ?)",
                (task_id, json.dumps(metadata)),
            )
