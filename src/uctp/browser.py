class BrowserRuntime:
    """Minimal Playwright launcher; no website actions are enabled in this baseline."""

    def open_browser(self, headless: bool = False):
        try:
            from playwright.sync_api import sync_playwright
        except ImportError as exc:
            raise RuntimeError("Install browser extras: pip install -e '.[browser]'") from exc
        manager = sync_playwright().start()
        browser = manager.chromium.launch(headless=headless)
        return manager, browser
