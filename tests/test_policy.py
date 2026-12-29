import pytest
from uctp.policy import require_approval
from uctp.errors import PolicyError


def test_approval_required_by_default():
    with pytest.raises(PolicyError):
        require_approval({}, {})


def test_explicit_approval_passes():
    require_approval({"requires_approval": True}, {"approved": True})


def test_no_approval_needed_when_policy_says_so():
    require_approval({"requires_approval": False}, {})
