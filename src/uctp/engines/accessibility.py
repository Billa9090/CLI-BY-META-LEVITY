from typing import Any, Dict
from playwright.sync_api import Page
from uctp.engines.dom import ActionResult


class AccessibilityEngine:
    """Semantic accessibility-tree engine (Gate 8)."""

    def execute_step(self, page: Page, step: Dict[str, Any]) -> ActionResult:
        action = step.get("action", "")
        if action == "a11y_snapshot":
            tree = page.accessibility.snapshot()
            return ActionResult(
                action="a11y_snapshot",
                success=tree is not None,
                verified=tree is not None,
                detail="Captured accessibility tree" if tree else "Empty accessibility tree",
                data={"tree": tree},
            )

        if action == "a11y_click":
            role = step.get("role", "button")
            name = step["name"]
            page.get_by_role(role, name=name).first.click()
            return ActionResult(
                action="a11y_click",
                success=True,
                verified=True,
                detail=f"Clicked {role} '{name}'",
            )

        return ActionResult(action=action, success=False, verified=False, detail=f"Unsupported a11y action: {action}")
