from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, Dict, List


@dataclass(frozen=True)
class ProviderCapabilities:
    name: str
    supports_json: bool = True
    supports_vision: bool = False
    supports_tools: bool = True


@dataclass
class NormalizedPlan:
    provider: str
    steps: List[Dict[str, Any]] = field(default_factory=list)
    raw_summary: str = ""


class ProviderAdapter(ABC):
    """Provider-neutral AI adapter boundary (Gate 7).

    Vendor SDK objects and raw responses must never leak outside this boundary.
    """

    @abstractmethod
    def capabilities(self) -> ProviderCapabilities:
        raise NotImplementedError

    @abstractmethod
    def plan_task(self, request_text: str, target_url: str, context: Dict[str, Any] | None = None) -> NormalizedPlan:
        raise NotImplementedError
