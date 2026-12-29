from typing import Protocol, Any


class ProviderAdapter(Protocol):
    def interpret(self, request: dict[str, Any]) -> dict[str, Any]: ...


class ExecutionAdapter(Protocol):
    def execute(self, plan: dict[str, Any], context: dict[str, Any]) -> dict[str, Any]: ...
