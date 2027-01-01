from uctp.observability import AuditLogger
from uctp.orchestrator import CheckpointStore, TaskOrchestrator
from uctp.providers.mock_adapter import MockProviderAdapter
from uctp.providers.registry import ModelCapabilityRegistry
from uctp.sessions import SessionManager


def test_e2e_mvp_flow(tmp_path):
    reg = ModelCapabilityRegistry()
    reg.register(MockProviderAdapter())
    provider = reg.select(preferred="mock")

    sessions = SessionManager(tmp_path / "sessions")
    session = sessions.create_session("e2e-s1", persistent=False)

    checkpoints = CheckpointStore(tmp_path / "cp.db")
    audit = AuditLogger(tmp_path / "audit.jsonl")

    orch = TaskOrchestrator(provider=provider, headless=True, checkpoint_store=checkpoints, audit_logger=audit)
    res = orch.run("Check title", "https://example.com", task_id="e2e-1", approved=True)

    assert res["status"] == "succeeded"
    assert checkpoints.load("e2e-1")["status"] == "succeeded"
    assert (tmp_path / "audit.jsonl").exists()
    sessions.close_session(session.session_id)
