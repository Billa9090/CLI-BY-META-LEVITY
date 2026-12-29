from .errors import PolicyError


def require_approval(permission_context: dict, approval_context: dict) -> None:
    """Fail closed unless the request carries an explicit approval."""
    if permission_context.get("requires_approval", True):
        if approval_context.get("approved") is not True:
            raise PolicyError("Explicit approval is required before execution")
