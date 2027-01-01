from uctp.orchestrator import CheckpointStore, TaskOrchestrator
from uctp.providers.base import NormalizedPlan, ProviderAdapter, ProviderCapabilities


class SubmitProvider(ProviderAdapter):
    def capabilities(self) -> ProviderCapabilities:
        return ProviderCapabilities(name="submit-mock")

    def plan_task(self, request_text: str, target_url: str, context=None) -> NormalizedPlan:
        return NormalizedPlan(
            provider="submit-mock",
            steps=[{"action": "submit", "selector": "#final-submit"}],
        )


def test_approval_gate_blocks_consequential_action(tmp_path):
    store = CheckpointStore(tmp_path / "cp.db")
    orch = TaskOrchestrator(provider=SubmitProvider(), checkpoint_store=store)
    res = orch.run("Submit form", "https://example.com", task_id="t-1", approved=False)
    assert res["status"] == "needs_approval"
    assert res["approval_request"]["action"] == "submit"

    saved = store.load("t-1")
    assert saved is not None
    assert saved["status"] == "needs_approval"
