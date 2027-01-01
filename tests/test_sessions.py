import pytest
from uctp.errors import PolicyError
from uctp.sessions import SessionManager


def test_ephemeral_session_default(tmp_path):
    mgr = SessionManager(tmp_path)
    info = mgr.create_session("s-1")
    assert info.persistent is False
    assert info.storage_dir is None
    mgr.close_session("s-1")
    assert mgr.get_session("s-1") is None


def test_persistent_session_requires_authorization(tmp_path):
    mgr = SessionManager(tmp_path)
    with pytest.raises(PolicyError):
        mgr.create_session("s-2", persistent=True, authorized=False)

    info = mgr.create_session("s-2", persistent=True, authorized=True)
    assert info.persistent is True
    assert info.storage_dir is not None
    assert info.storage_dir.exists()
