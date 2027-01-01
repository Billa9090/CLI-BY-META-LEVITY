from typing import Any, Dict, Iterable
from urllib.parse import urlparse
from uctp.engines.dom import ActionResult
from uctp.errors import PolicyError


class AuthorizedAPIEngine:
    """Authorized HTTP API execution engine (Gate 8). Rejects unapproved domains."""

    def __init__(self, allowed_domains: Iterable[str] = (), timeout: float = 15.0):
        self.allowed_domains = {d.lower() for d in allowed_domains}
        self.timeout = timeout

    def _check_domain(self, url: str) -> None:
        host = (urlparse(url).hostname or "").lower()
        if not host or (self.allowed_domains and host not in self.allowed_domains):
            raise PolicyError(f"API domain not authorized: {host or url}")

    def execute_step(self, step: Dict[str, Any]) -> ActionResult:
        url = step["url"]
        method = step.get("method", "GET").upper()
        self._check_domain(url)
        import httpx

        with httpx.Client(timeout=self.timeout) as client:
            resp = client.request(method, url, json=step.get("json"), headers=step.get("headers"))
            ok = 200 <= resp.status_code < 300
            return ActionResult(
                action=f"api_{method.lower()}",
                success=ok,
                verified=ok,
                detail=f"HTTP {resp.status_code} from {url}",
                data={"status_code": resp.status_code},
            )
