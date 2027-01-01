from uctp.engines.dom import DOMExecutionEngine


class FakeLocator:
    def __init__(self, text):
        self._text = text

    @property
    def first(self):
        return self

    def inner_text(self, timeout=None):
        return self._text


class FakePage:
    url = "https://example.com/"

    def title(self):
        return "Example Domain"

    def locator(self, selector):
        assert selector == "h1"
        return FakeLocator("Example Domain")

    def screenshot(self, path):
        with open(path, "wb") as f:
            f.write(b"fake-png")


def test_snapshot_returns_title_heading_and_path(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    result = DOMExecutionEngine().execute_step(FakePage(), {"action": "snapshot"})
    assert result.success is True
    assert result.data["title"] == "Example Domain"
    assert result.data["heading"] == "Example Domain"
    assert result.data["snapshot_path"].endswith(".png")
    assert (tmp_path / result.data["snapshot_path"]).exists()
