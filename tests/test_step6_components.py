import pytest
from uctp.engines.api import AuthorizedAPIEngine
from uctp.errors import PolicyError
from uctp.providers.mock_adapter import MockProviderAdapter
from uctp.providers.registry import ModelCapabilityRegistry
from uctp.secrets import SecretStore


def test_authorized_api_engine_blocks_unapproved_domain():
    engine = AuthorizedAPIEngine(allowed_domains=["api.example.com"])
    with pytest.raises(PolicyError):
        engine.execute_step({"url": "https://evil.com/data", "method": "GET"})


def test_secret_store_roundtrip(tmp_path):
    store = SecretStore(tmp_path / "secrets.json")
    store.set_secret("gemini_key", "AIza-test-123")
    assert store.get_secret("gemini_key") == "AIza-test-123"
    store.delete_secret("gemini_key")
    assert store.get_secret("gemini_key") is None


def test_model_capability_registry_selects_and_filters():
    reg = ModelCapabilityRegistry()
    reg.register(MockProviderAdapter())
    selected = reg.select(preferred="mock", requires_tools=True)
    assert selected.capabilities().name == "mock"
