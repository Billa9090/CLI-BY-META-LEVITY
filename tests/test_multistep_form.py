from uctp.browser import BrowserRuntime
from uctp.engines.dom import DOMExecutionEngine


def test_multistep_form_fill_click_and_verify():
    runtime = BrowserRuntime(headless=True)
    engine = DOMExecutionEngine()
    manager, browser = runtime.open_browser()
    context = None
    try:
        context = runtime.new_context(browser)
        page = runtime.new_page(context)
        page.set_content(
            """
            <html>
              <head><title>Form Page</title></head>
              <body>
                <input id="username" />
                <button id="go" onclick="document.title='Submitted'">Go</button>
              </body>
            </html>
            """
        )
        fill_res = engine.execute_step(page, {"action": "fill", "selector": "#username", "value": "levity"})
        assert fill_res.success is True
        assert fill_res.verified is True

        click_res = engine.execute_step(page, {"action": "click", "selector": "#go"})
        assert click_res.success is True

        snap = engine.execute_step(page, {"action": "snapshot"})
        assert snap.data["title"] == "Submitted"
    finally:
        runtime.close(manager, browser, context)
