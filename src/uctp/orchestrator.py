import json
import sqlite3
from pathlib import Path
from typing import Any, Dict, List
from uctp.browser import BrowserRuntime
from uctp.engines.accessibility import AccessibilityEngine
from uctp.engines.dom import ActionResult, DOMExecutionEngine
from uctp.engines.visual import VisualFallbackEngine
from uctp.observability import AuditLogger
from uctp.providers.base import ProviderAdapter

CONSEQUENTIAL_ACTIONS = {"submit", "payment", "upload", "delete", "publish"}


class CheckpointStore:
    """Minimal SQLite checkpoint store for non-secret task state (Gate 4)."""

    def __init__(self, db_path: Path | str = "uctp_checkpoints.db"):
        self.db_path = str(db_path)
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                "CREATE TABLE IF NOT EXISTS checkpoints (task_id TEXT PRIMARY KEY, status TEXT, data TEXT)"
            )

    def save(self, task_id: str, status: str, results: List[Dict[str, Any]]) -> None:
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                "INSERT OR REPLACE INTO checkpoints (task_id, status, data) VALUES (?, ?, ?)",
                (task_id, status, json.dumps(results)),
            )

    def load(self, task_id: str) -> Dict[str, Any] | None:
        with sqlite3.connect(self.db_path) as conn:
            row = conn.execute(
                "SELECT status, data FROM checkpoints WHERE task_id = ?", (task_id,)
            ).fetchone()
        if not row:
            return None
        return {"task_id": task_id, "status": row[0], "results": json.loads(row[1])}


class TaskOrchestrator:
    """In-process orchestrator with Policy Approval Gate and SQLite Checkpoints."""

    def __init__(
        self,
        provider: ProviderAdapter,
        headless: bool = True, keep_open: bool = False,
        checkpoint_store: CheckpointStore | None = None,
        audit_logger: AuditLogger | None = None,
    ):
        self.provider = provider
        self.runtime = BrowserRuntime(headless=headless)
        self.keep_open = keep_open
        self.dom_engine = DOMExecutionEngine()
        self.a11y_engine = AccessibilityEngine()
        self.visual_engine = VisualFallbackEngine()
        self.checkpoints = checkpoint_store or CheckpointStore()
        self.audit = audit_logger or AuditLogger()

    @staticmethod
    def _execute_with_retry(engine: Any, page: Any, step: Dict[str, Any], attempts: int = 2) -> ActionResult:
        """Phase 5 recovery: retry a failed step once before giving up."""
        result: ActionResult | None = None
        for _ in range(max(1, attempts)):
            try:
                result = engine.execute_step(page, step)
            except Exception as exc:  # engine raised instead of returning failure
                result = ActionResult(
                    action=step.get("action", ""),
                    success=False,
                    verified=False,
                    detail=f"Step error: {exc}",
                )
            if result.success and result.verified:
                return result
        assert result is not None
        return result

    def check_approval_gate(self, step: Dict[str, Any], approved: bool) -> Dict[str, Any] | None:
        action = step.get("action", "").lower()
        if (action in CONSEQUENTIAL_ACTIONS or step.get("requires_approval")) and not approved:
            return {
                "action": action,
                "target": step.get("selector") or step.get("url") or "unknown",
                "reason": "Consequential action requires explicit owner approval.",
            }
        return None

    def resume(
        self,
        request_text: str,
        target_url: str,
        task_id: str = "default-task",
        approved: bool = False,
    ) -> Dict[str, Any]:
        """Phase 5 resume: finished task returns saved result, unfinished runs again."""
        saved = self.checkpoints.load(task_id)
        if saved and saved.get("status") == "succeeded":
            return {
                "status": "succeeded",
                "task_id": task_id,
                "provider": self.provider.capabilities().name,
                "steps_executed": len(saved.get("results", [])),
                "results": saved.get("results", []),
                "resumed": True,
            }
        return self.run(request_text, target_url, task_id=task_id, approved=approved)

    def run(
        self,
        request_text: str,
        target_url: str,
        task_id: str = "default-task",
        approved: bool = False,
    ) -> Dict[str, Any]:
        plan = self.provider.plan_task(request_text=request_text, target_url=target_url)

        for step in plan.steps:
            gate = self.check_approval_gate(step, approved=approved)
            if gate is not None:
                self.checkpoints.save(task_id, "needs_approval", [])
                return {
                    "status": "needs_approval",
                    "task_id": task_id,
                    "provider": plan.provider,
                    "approval_request": gate,
                    "steps_executed": 0,
                    "results": [],
                }

        manager, browser = self.runtime.open_browser()
        context = None
        results: List[ActionResult] = []
        try:
            context = self.runtime.new_context(browser)
            page = self.runtime.new_page(context)
            steps = list(plan.steps)
            i = 0
            while i < len(steps):
                step = steps[i]; i += 1
                action = step.get("action", "")
                if action == "navigate":
                    self.runtime.navigate(page, step["url"])
                    results.append(ActionResult(action="navigate", success=True, verified=True, detail=page.url))
                elif action.startswith("a11y_"):
                    results.append(self._execute_with_retry(self.a11y_engine, page, step))
                elif action == "screenshot":
                    results.append(self._execute_with_retry(self.visual_engine, page, step))
                else:
                    result = self._execute_with_retry(self.dom_engine, page, step)
                    results.append(result)
                    if step.get("action") == "links" and result.success:
                        # Asal link dekh kar dobara plan banao, andaza nahi
                        try:
                            seen = (result.data or {}).get("text", "")
                            new_plan = self.provider.plan_task(request_text=request_text + "\nPage par asal link ye hain, inmein se kaam se milta link chuno, jaise land record ke liye Citizen Login, aur usi link par navigate karo, naya link mat banao:\n" + seen[:4000], target_url=page.url)
                            rest = [x for x in new_plan.steps if x.get("action") not in ("links",)]
                            if rest:
                                steps = steps[:i] + rest
                        except Exception:
                            pass
        finally:
            if not self.keep_open:
                self.runtime.close(manager, browser, context)
            else:
                # Window khuli rahegi, Kumar takeover kar sakta hai
                import threading
                threading.Thread(target=lambda: __import__("time").sleep(3600), daemon=True).start()

        all_ok = all(r.success and r.verified for r in results)
        status = "succeeded" if all_ok else "failed"
        serialized = [r.__dict__ for r in results]
        self.checkpoints.save(task_id, status, serialized)
        self.audit.log_event("task_finished", task_id, {"status": status, "steps": len(results)})
        return {
            "status": status,
            "task_id": task_id,
            "provider": plan.provider,
            "steps_executed": len(results),
            "results": serialized,
        }
