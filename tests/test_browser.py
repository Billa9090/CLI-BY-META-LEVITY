import pytest

from uctp.browser import BrowserRuntime


class FakePage:
    def __init__(self):
        self.visited_url = None

    def goto(self, url, wait_until=None):
        self.visited_url = url


def test_browser_context_and_page_lifecycle():
    runtime = BrowserRuntime(headless=True)
    manager, browser = runtime.open_browser()
    context = None

    try:
        context = runtime.new_context(browser)
        page = runtime.new_page(context)

        page.set_content(
            "<html><title>UCTP Browser Test</title></html>"
        )

        assert page.title() == "UCTP Browser Test"
        assert page.url == "about:blank"

    finally:
        runtime.close(manager, browser, context)


def test_navigate_accepts_http_url():
    runtime = BrowserRuntime()
    page = FakePage()

    runtime.navigate(page, "https://example.com")

    assert page.visited_url == "https://example.com"


@pytest.mark.parametrize(
    "url",
    [
        "file:///C:/secret.txt",
        "javascript:alert(1)",
        "ftp://example.com",
        "invalid-url",
    ],
)
def test_navigate_rejects_unsafe_url(url):
    runtime = BrowserRuntime()
    page = FakePage()

    with pytest.raises(ValueError):
        runtime.navigate(page, url)

    assert page.visited_url is None