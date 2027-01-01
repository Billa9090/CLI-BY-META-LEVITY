from typing import Dict, List
from uctp.errors import UCTPError
from uctp.providers.base import ProviderAdapter


class ModelCapabilityRegistry:
    """Registry for selecting compatible AI providers and controlled fallback."""

    def __init__(self) -> None:
        self._adapters: Dict[str, ProviderAdapter] = {}

    def register(self, adapter: ProviderAdapter) -> None:
        caps = adapter.capabilities()
        self._adapters[caps.name] = adapter

    def select(
        self,
        preferred: str | None = None,
        requires_vision: bool = False,
        requires_tools: bool = False,
    ) -> ProviderAdapter:
        candidates: List[ProviderAdapter] = []
        if preferred and preferred in self._adapters:
            candidates.append(self._adapters[preferred])
        candidates.extend(a for name, a in self._adapters.items() if name != preferred)

        for adapter in candidates:
            caps = adapter.capabilities()
            if requires_vision and not caps.supports_vision:
                continue
            if requires_tools and not caps.supports_tools:
                continue
            return adapter

        raise UCTPError("No compatible AI provider found in registry.", code="NO_PROVIDER")
