from uctp.orchestrator import CheckpointStore, TaskOrchestrator
from uctp.providers.mock_adapter import MockProviderAdapter


def test_resume_returns_saved_success(tmp_path):
    store = CheckpointStore(tmp_path / "cp.db")
    store.save("t-1", "succeeded", [{"action": "navigate", "success": True}])
    orch = TaskOrchestrator(MockProviderAdapter(), checkpoint_store=store)
    out = orch.resume("anything", "https://example.com", task_id="t-1")
    assert out["status"] == "succeeded"
    assert out["resumed"] is True
    assert out["steps_executed"] == 1
