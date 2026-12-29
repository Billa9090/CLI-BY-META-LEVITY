class UCTPError(Exception):
    """Base error for UCTP validation and policy failures."""


class ContractError(UCTPError):
    pass


class PolicyError(UCTPError):
    pass
