from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from flowcurriculum_r0.schemas.base import to_plain_dict


@dataclass(slots=True)
class ToolSpec:
    name: str
    description: str
    parameters: dict[str, str] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "ToolSpec":
        return cls(
            name=str(data["name"]),
            description=str(data.get("description", "")),
            parameters=dict(data.get("parameters", {})),
        )


@dataclass(slots=True)
class ToolCall:
    name: str
    arguments: dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "ToolCall":
        return cls(name=str(data["name"]), arguments=dict(data.get("arguments", {})))


@dataclass(slots=True)
class TaskSpec:
    domain: str
    context_type: str = "synthetic"
    source: str = "baseline"
    metadata: dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "TaskSpec":
        return cls(
            domain=str(data.get("domain", "unknown")),
            context_type=str(data.get("context_type", "synthetic")),
            source=str(data.get("source", "baseline")),
            metadata=dict(data.get("metadata", {})),
        )


@dataclass(slots=True)
class TaskRecord:
    task_id: str
    round_id: int
    query: str
    tool_menu: list[ToolSpec]
    gold_calls: list[ToolCall]
    spec: TaskSpec
    source: str = "baseline"

    def to_dict(self) -> dict[str, Any]:
        return to_plain_dict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "TaskRecord":
        return cls(
            task_id=str(data["task_id"]),
            round_id=int(data["round_id"]),
            query=str(data["query"]),
            tool_menu=[ToolSpec.from_dict(item) for item in data.get("tool_menu", [])],
            gold_calls=[ToolCall.from_dict(item) for item in data.get("gold_calls", [])],
            spec=TaskSpec.from_dict(data.get("spec", {})),
            source=str(data.get("source", "baseline")),
        )
