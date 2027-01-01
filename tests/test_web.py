from uctp.web import PAGE


def test_web_page_has_task_url_provider_run():
    for word in ["task", "url", "provider", "Run", "gemini"]:
        assert word in PAGE
