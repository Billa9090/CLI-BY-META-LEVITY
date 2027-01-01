from typing import Any, Dict, List
from uctp.browser import BrowserRuntime
from uctp.engines.dom import ActionResult, DOMExecutionEngine
from uctp.providers.base import ProviderAdapter


class TaskOrchestrator:
    """In-process orchestrator connecting ProviderAdapter, BrowserRuntime, and DOMExecutionEngine."""

    def __init__(self, provider: ProviderAdapter, headless: bool = True):
        self.provider = provider
        self.runtime = BrowserRuntime(headless=headless)
        self.dom_engine = DOMExecutionEngine()

    def run(self, request_text: str, target_url: str) -> Dict[str, Any]:
        plan = self.provider.plan_task(request_text=request_text, target_url=target_url)
        manager, browser = self.runtime.open_browser()
        context = None
        results: List[ActionResult] = []
        try:
            context = self.runtime.new_context(browser)
            page = self.runtime.new_page(context)
            for step in plan.steps:
                if step.get("action") == "navigate":
                    self.runtime.navigate(page, step["url"])
                    results.append(ActionResult(action="navigate", success=True, verified=True, detail=page.url))
                else:
                    results.append(self.dom_engine.execute_step(page, step))
        finally:
            self.runtime.close(manager, browser, context)

        all_ok = all(r.success and r.verified for r in results)
        return {
            "status": "succeeded" if all_ok else "failed",
            "provider": plan.provider,
            "steps_executed": len(results),
            "results": [r.__dict__ for r in results],
        }
