from uctp.engines.dom import ActionResult
from uctp.orchestrator import TaskOrchestrator
from uctp.providers.mock_adapter import MockProviderAdapter


class FlakyEngine:
    def __init__(self):
        self.calls = 0

    def execute_step(self, page, step):
        self.calls += 1
        if self.calls == 1:
            return ActionResult(action="snapshot", success=False, verified=False, detail="flaky")
        return ActionResult(action="snapshot", success=True, verified=True, detail="ok")


class RaisingEngine:
    def __init__(self):
        self.calls = 0

    def execute_step(self, page, step):
        self.calls += 1
        if self.calls == 1:
            raise RuntimeError("boom")
        return ActionResult(action="snapshot", success=True, verified=True, detail="ok")


def test_failed_step_is_retried_once():
    engine = FlakyEngine()
    result = TaskOrchestrator._execute_with_retry(engine, page=None, step={"action": "snapshot"})
    assert result.success is True
    assert engine.calls == 2


def test_raising_step_is_retried_once():
    engine = RaisingEngine()
    result = TaskOrchestrator._execute_with_retry(engine, page=None, step={"action": "snapshot"})
    assert result.success is True
    assert engine.calls == 2
