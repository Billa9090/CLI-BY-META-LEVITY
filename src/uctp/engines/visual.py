from pathlib import Path
from typing import Any, Dict
from playwright.sync_api import Page
from uctp.engines.dom import ActionResult


class VisualFallbackEngine:
    """Visual/screenshot fallback engine when DOM/Accessibility are insufficient (Gate 8)."""

    def execute_step(self, page: Page, step: Dict[str, Any]) -> ActionResult:
        action = step.get("action", "")
        if action == "screenshot":
            out_path = Path(step.get("path", "screenshot.png"))
            page.screenshot(path=str(out_path))
            exists = out_path.exists()
            return ActionResult(
                action="screenshot",
                success=exists,
                verified=exists,
                detail=f"Saved screenshot to {out_path}" if exists else "Screenshot failed",
                data={"path": str(out_path)},
            )

        return ActionResult(action=action, success=False, verified=False, detail=f"Unsupported visual action: {action}")
