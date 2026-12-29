import pytest
from uctp.contract import validate_request
from uctp.errors import ContractError

BASE = {
    "protocol_version": "1.0", "task_id": "t1", "request": {},
    "target": {}, "session_ref": {}, "constraints": {},
    "permission_context": {}, "approval_context": {}, "metadata": {},
}


def test_valid_request():
    assert validate_request(BASE) == BASE


def test_rejects_missing_field():
    bad = dict(BASE)
    bad.pop("target")
    with pytest.raises(ValueError):
        validate_request(bad)


def test_rejects_unknown_field():
    bad = dict(BASE, surprise=True)
    with pytest.raises(ValueError):
        validate_request(bad)


def test_rejects_wrong_protocol():
    bad = dict(BASE, protocol_version="2.0")
    with pytest.raises(ValueError):
        validate_request(bad)
