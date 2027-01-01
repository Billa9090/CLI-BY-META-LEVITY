import base64
import json
from pathlib import Path
from typing import Dict


class SecretStore:
    """Small secret-store boundary (Gate 4). Never stores secrets in SQLite or logs."""

    def __init__(self, store_path: Path | str | None = None):
        self._store_path = Path(store_path) if store_path else None
        self._memory: Dict[str, str] = {}
        if self._store_path and self._store_path.exists():
            raw = json.loads(self._store_path.read_text(encoding="utf-8"))
            self._memory = {k: base64.b64decode(v.encode()).decode() for k, v in raw.items()}

    def set_secret(self, name: str, value: str) -> None:
        self._memory[name] = value
        self._persist()

    def get_secret(self, name: str) -> str | None:
        return self._memory.get(name)

    def delete_secret(self, name: str) -> None:
        self._memory.pop(name, None)
        self._persist()

    def _persist(self) -> None:
        if self._store_path:
            encoded = {k: base64.b64encode(v.encode()).decode() for k, v in self._memory.items()}
            self._store_path.write_text(json.dumps(encoded), encoding="utf-8")
