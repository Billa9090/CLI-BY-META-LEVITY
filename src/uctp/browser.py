from playwright.sync_api import Browser, BrowserContext, Page, Playwright, sync_playwright
from urllib.parse import urlparse


class BrowserRuntime:
    """Temporary, isolated Playwright browser runtime."""

    def __init__(self, headless: bool = False, timeout_ms: int = 15000):
        self.headless = headless
        self.timeout_ms = timeout_ms

    def open_browser(self) -> tuple[Playwright, Browser]:
        manager = sync_playwright().start()

        try:
            browser = manager.chromium.launch(
                headless=self.headless
            )
            return manager, browser
        except Exception:
            manager.stop()
            raise
    def connect_over_cdp(
            self,
            endpoint_url: str = "http://127.0.0.1:9222"
        ) -> tuple[Playwright, Browser]:
            manager = sync_playwright().start()

            try:
                browser = manager.chromium.connect_over_cdp(endpoint_url)
                return manager, browser
            except Exception:
                manager.stop()
                raise
    def new_context(self, browser: Browser) -> BrowserContext:
        return browser.new_context(
            accept_downloads=False,
            viewport={"width": 1366, "height": 768},
            locale="en-US"
        )

    def open_persistent_context(self, storage_dir) -> tuple[Playwright, BrowserContext]:
        """Login session save rakhna: same folder dobara khule to login bana rahe."""
        from pathlib import Path

        path = Path(storage_dir)
        path.mkdir(parents=True, exist_ok=True)
        manager = sync_playwright().start()
        try:
            context = manager.chromium.launch_persistent_context(
                user_data_dir=str(path),
                headless=self.headless,
                accept_downloads=False,
                viewport={"width": 1366, "height": 768},
                locale="en-US",
            )
            return manager, context
        except Exception:
            manager.stop()
            raise

    @staticmethod
    def close_persistent(manager: Playwright, context: BrowserContext) -> None:
        try:
            context.close()
        finally:
            manager.stop()

    def new_page(self, context: BrowserContext) -> Page:
        page = context.new_page()
        page.set_default_timeout(self.timeout_ms)
        return page

    def navigate(self, page: Page, url: str) -> None:
        parsed = urlparse(url)

        if parsed.scheme not in ("http", "https") or not parsed.netloc:
            raise ValueError("Only valid HTTP/HTTPS URLs are allowed.")

        page.goto(url, wait_until="domcontentloaded")

    @staticmethod
    def close(
        manager: Playwright,
        browser: Browser,
        context: BrowserContext | None = None
    ) -> None:
        try:
            if context is not None:
                context.close()
            browser.close()
        finally:
            manager.stop()