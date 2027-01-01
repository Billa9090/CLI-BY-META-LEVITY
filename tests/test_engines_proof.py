import pytest

from uctp.engines.api import AuthorizedAPIEngine
from uctp.engines.visual import VisualFallbackEngine
from uctp.errors import PolicyError
from uctp.providers.mock_adapter import MockProviderAdapter


def test_api_engine_rejects_unauthorized_domain():
    engine = AuthorizedAPIEngine(allowed_domains=["example.com"])
    with pytest.raises(PolicyError):
        engine.execute_step({"url": "https://evil.example.net/x"})


def test_visual_engine_screenshot(tmp_path):
    class FakePage:
        def screenshot(self, path):
            with open(path, "wb") as f:
                f.write(b"png")

    out = tmp_path / "shot.png"
    result = VisualFallbackEngine().execute_step(FakePage(), {"action": "screenshot", "path": str(out)})
    assert result.success is True
    assert out.exists()


def test_second_provider_same_task_shape():
    plan = MockProviderAdapter().plan_task("Open Wikipedia and snapshot", "https://www.wikipedia.org")
    assert plan.provider == "mock"
    assert [s["action"] for s in plan.steps] == ["navigate", "snapshot"]


def test_load_many_plans_fast():
    adapter = MockProviderAdapter()
    for i in range(200):
        plan = adapter.plan_task(f"task {i}", "https://example.com")
        assert len(plan.steps) == 2
