from typing import Any

REQUEST_FIELDS = {
    "protocol_version", "task_id", "request", "target", "session_ref",
    "constraints", "permission_context", "approval_context", "metadata",
}
RESPONSE_FIELDS = {
    "protocol_version", "task_id", "status", "result", "steps", "evidence",
    "error", "approval_request", "timing",
}
STATUSES = {"accepted", "running", "needs_approval", "succeeded", "failed", "cancelled"}


def validate_request(data: Any) -> dict:
    if not isinstance(data, dict):
        raise ValueError("Request must be a JSON object")
    missing = REQUEST_FIELDS - data.keys()
    extra = data.keys() - REQUEST_FIELDS
    if missing:
        raise ValueError(f"Missing request fields: {sorted(missing)}")
    if extra:
        raise ValueError(f"Unknown request fields: {sorted(extra)}")
    if data["protocol_version"] != "1.0":
        raise ValueError("Unsupported protocol_version; expected '1.0'")
    if not isinstance(data["task_id"], str) or not data["task_id"].strip():
        raise ValueError("task_id must be a non-empty string")
    for key in REQUEST_FIELDS - {"protocol_version", "task_id"}:
        if not isinstance(data[key], dict):
            raise ValueError(f"{key} must be an object")
    return data


def validate_response(data: Any) -> dict:
    if not isinstance(data, dict):
        raise ValueError("Response must be a JSON object")
    missing = RESPONSE_FIELDS - data.keys()
    extra = data.keys() - RESPONSE_FIELDS
    if missing or extra:
        raise ValueError(f"Invalid response fields; missing={sorted(missing)}, extra={sorted(extra)}")
    if data["status"] not in STATUSES:
        raise ValueError(f"Invalid status: {data['status']}")
    return data
