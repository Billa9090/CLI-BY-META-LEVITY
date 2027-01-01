from uctp.engines.dom import DOMExecutionEngine
from uctp.providers.mock_adapter import MockProviderAdapter


class FakeLocator:
    def __init__(self):
        self.value = ""
        self.clicked = False
        self.selected = None

    @property
    def first(self):
        return self

    def click(self):
        self.clicked = True

    def fill(self, value: str):
        self.value = value

    def input_value(self) -> str:
        return self.value

    def select_option(self, value: str):
        self.selected = value


class FakePage:
    def __init__(self):
        self.locators = {}
        self.url = "https://example.com"

    def locator(self, selector: str):
        return self.locators.setdefault(selector, FakeLocator())

    def title(self) -> str:
        return "Example Domain"


def test_mock_provider_plans_deterministically():
    adapter = MockProviderAdapter()
    caps = adapter.capabilities()
    plan = adapter.plan_task("Check title", "https://example.com")
    assert caps.name == "mock"
    assert plan.provider == "mock"
    assert len(plan.steps) == 2
    assert plan.steps[0]["action"] == "navigate"


def test_dom_engine_fill_and_verify():
    engine = DOMExecutionEngine()
    page = FakePage()
    res = engine.execute_step(page, {"action": "fill", "selector": "#name", "value": "Mairaj"})
    assert res.success is True
    assert res.verified is True

    snap = engine.execute_step(page, {"action": "snapshot"})
    assert snap.success is True
    assert snap.data["title"] == "Example Domain"
