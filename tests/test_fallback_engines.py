from pathlib import Path
from uctp.engines.accessibility import AccessibilityEngine
from uctp.engines.visual import VisualFallbackEngine


class FakeA11y:
    def snapshot(self):
        return {"role": "WebArea", "name": "Example"}


class FakeRoleLocator:
    def __init__(self):
        self.clicked = False

    @property
    def first(self):
        return self

    def click(self):
        self.clicked = True


class FakePage:
    def __init__(self):
        self.accessibility = FakeA11y()
        self.role_locator = FakeRoleLocator()

    def get_by_role(self, role: str, name: str):
        return self.role_locator

    def screenshot(self, path: str):
        Path(path).write_bytes(b"PNGDATA")


def test_accessibility_engine_snapshot_and_click():
    engine = AccessibilityEngine()
    page = FakePage()

    snap = engine.execute_step(page, {"action": "a11y_snapshot"})
    assert snap.success is True
    assert snap.data["tree"]["role"] == "WebArea"

    clk = engine.execute_step(page, {"action": "a11y_click", "role": "button", "name": "Submit"})
    assert clk.success is True
    assert page.role_locator.clicked is True


def test_visual_fallback_engine_screenshot(tmp_path):
    engine = VisualFallbackEngine()
    page = FakePage()
    out = tmp_path / "shot.png"

    res = engine.execute_step(page, {"action": "screenshot", "path": str(out)})
    assert res.success is True
    assert res.verified is True
    assert out.exists()
