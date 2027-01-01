from typing import Any, Dict
from uctp.providers.base import NormalizedPlan, ProviderAdapter, ProviderCapabilities


class MockProviderAdapter(ProviderAdapter):
    """Deterministic local mock adapter for offline contract and orchestration testing."""

    def capabilities(self) -> ProviderCapabilities:
        return ProviderCapabilities(name="mock", supports_json=True, supports_vision=False, supports_tools=True)

    def plan_task(self, request_text: str, target_url: str, context: Dict[str, Any] | None = None) -> NormalizedPlan:
        steps = [
            {"action": "navigate", "url": target_url},
            {"action": "snapshot", "reason": f"Inspect page for: {request_text}"},
        ]
        return NormalizedPlan(
            provider="mock",
            steps=steps,
            raw_summary=f"Planned {len(steps)} deterministic steps for {target_url}",
        )
