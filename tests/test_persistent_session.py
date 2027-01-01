from uctp.browser import BrowserRuntime


def test_login_session_survives_reopen(tmp_path):
    runtime = BrowserRuntime(headless=True)
    manager, context = runtime.open_persistent_context(tmp_path / "profile")
    try:
        page = runtime.new_page(context)
        runtime.navigate(page, "https://example.com")
        page.evaluate("localStorage.setItem('login', 'saved')")
    finally:
        runtime.close_persistent(manager, context)

    manager, context = runtime.open_persistent_context(tmp_path / "profile")
    try:
        page = runtime.new_page(context)
        runtime.navigate(page, "https://example.com")
        assert page.evaluate("localStorage.getItem('login')") == "saved"
    finally:
        runtime.close_persistent(manager, context)
