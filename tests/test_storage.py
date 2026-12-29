import pytest
from uctp.storage import MetadataStore


def test_saves_safe_metadata(tmp_path):
    store = MetadataStore(tmp_path / "meta.db")
    store.save_metadata("t1", {"source": "test"})


@pytest.mark.parametrize("key", ["password", "api_token", "session_cookie", "auth_data"])
def test_rejects_secret_like_keys(tmp_path, key):
    store = MetadataStore(tmp_path / "meta.db")
    with pytest.raises(ValueError):
        store.save_metadata("t1", {key: "do-not-store"})
