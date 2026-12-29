class UCTPError(Exception):
    """Base exception for UCTP."""


class ContractError(UCTPError):
    """Raised when a UCTP request is invalid."""


class PolicyError(UCTPError):
    """Raised when an execution policy is violated."""