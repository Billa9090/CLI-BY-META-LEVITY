from dataclasses import dataclass
from pathlib import Path
from typing import Dict
from uctp.errors import PolicyError


@dataclass
class SessionInfo:
    session_id: str
    persistent: bool
    authorized: bool
    storage_dir: Path | None = None


class SessionManager:
    """Manages isolated ephemeral and explicitly authorized persistent browser sessions (Gate 5)."""

    def __init__(self, base_dir: Path | str = "uctp_sessions"):
        self.base_dir = Path(base_dir)
        self._active: Dict[str, SessionInfo] = {}

    def create_session(self, session_id: str, persistent: bool = False, authorized: bool = False) -> SessionInfo:
        if persistent and not authorized:
            raise PolicyError("Persistent session reuse requires explicit authorization.")

        storage_dir = None
        if persistent:
            storage_dir = self.base_dir / session_id
            storage_dir.mkdir(parents=True, exist_ok=True)

        info = SessionInfo(
            session_id=session_id,
            persistent=persistent,
            authorized=authorized,
            storage_dir=storage_dir,
        )
        self._active[session_id] = info
        return info

    def close_session(self, session_id: str) -> None:
        self._active.pop(session_id, None)

    def get_session(self, session_id: str) -> SessionInfo | None:
        return self._active.get(session_id)
