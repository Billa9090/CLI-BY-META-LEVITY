from uctp.browser import BrowserRuntime
from uctp.sessions import SessionManager


def test_persistent_sessions_have_separate_storage(tmp_path):
    mgr = SessionManager(tmp_path)
    a = mgr.create_session("user-a", persistent=True, authorized=True)
    b = mgr.create_session("user-b", persistent=True, authorized=True)
    assert a.storage_dir != b.storage_dir
    (a.storage_dir / "cookie.txt").write_text("a-only", encoding="utf-8")
    assert not (b.storage_dir / "cookie.txt").exists()


def test_browser_contexts_do_not_share_storage():
    runtime = BrowserRuntime(headless=True)
    manager, browser = runtime.open_browser()
    ctx_a = ctx_b = None
    try:
        ctx_a = runtime.new_context(browser)
        ctx_b = runtime.new_context(browser)
        page_a = runtime.new_page(ctx_a)
        page_b = runtime.new_page(ctx_b)
        page_a.set_content("<html><title>A</title></html>")
        page_b.set_content("<html><title>B</title></html>")
        page_a.evaluate("localStorage.setItem('secret', 'a-only')")
        assert page_a.evaluate("localStorage.getItem('secret')") == "a-only"
        assert page_b.evaluate("localStorage.getItem('secret')") is None
    finally:
        for ctx in (ctx_a, ctx_b):
            if ctx is not None:
                ctx.close()
        runtime.close(manager, browser)
