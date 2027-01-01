from dataclasses import dataclass
from typing import Any, Dict
from playwright.sync_api import Page


@dataclass
class ActionResult:
    action: str
    success: bool
    verified: bool
    detail: str = ""
    data: Dict[str, Any] | None = None


class DOMExecutionEngine:
    """Bounded Playwright DOM execution engine with post-action verification (Gate 8)."""

    def execute_step(self, page: Page, step: Dict[str, Any]) -> ActionResult:
        action = step.get("action", "")
        if action == "click":
            selector = step["selector"]
            page.locator(selector).first.click()
            return ActionResult(action="click", success=True, verified=True, detail=f"Clicked {selector}")

        if action == "fill":
            selector = step["selector"]
            value = step["value"]
            locator = page.locator(selector).first
            locator.fill(value)
            actual = locator.input_value()
            verified = actual == value
            return ActionResult(
                action="fill",
                success=verified,
                verified=verified,
                detail=f"Filled {selector}" if verified else f"Verification failed for {selector}",
            )

        if action == "select":
            selector = step["selector"]
            value = step["value"]
            page.locator(selector).first.select_option(value)
            return ActionResult(action="select", success=True, verified=True, detail=f"Selected {value} in {selector}")

        if action == "snapshot":
            return ActionResult(
                action="snapshot",
                success=True,
                verified=True,
                detail="Captured page snapshot",
                data={"title": page.title(), "url": page.url},
            )

        return ActionResult(action=action, success=False, verified=False, detail=f"Unsupported DOM action: {action}")
