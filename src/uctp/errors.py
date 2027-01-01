from typing import Any, Dict

SENSITIVE_KEYS = ("password", "token", "secret", "api_key", "key")


def _redact(obj: Any) -> Any:
    if isinstance(obj, dict):
        return {
            k: ("***REDACTED***" if any(s in k.lower() for s in SENSITIVE_KEYS) else _redact(v))
            for k, v in obj.items()
        }
    if isinstance(obj, list):
        return [_redact(item) for item in obj]
    return obj


class UCTPError(Exception):
    default_code = "UCTP_ERROR"
    default_category = "internal"

    def __init__(
        self,
        message: str,
        *,
        code: str | None = None,
        category: str | None = None,
        retryable: bool = False,
        details: Dict[str, Any] | None = None,
    ):
        super().__init__(message)
        self.message = message
        self.code = code or self.default_code
        self.category = category or self.default_category
        self.retryable = retryable
        self.details = _redact(details or {})

    def to_dict(self) -> Dict[str, Any]:
        return {
            "code": self.code,
            "category": self.category,
            "message": self.message,
            "retryable": self.retryable,
            "details": self.details,
        }


class ContractError(UCTPError):
    default_code = "INVALID_CONTRACT"
    default_category = "contract"


class PolicyError(UCTPError):
    default_code = "POLICY_VIOLATION"
    default_category = "policy"
