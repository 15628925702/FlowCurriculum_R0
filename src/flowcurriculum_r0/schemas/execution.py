from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any

from flowcurriculum_r0.schemas.base import to_plain_dict


class ErrorType(str, Enum):
    NONE = "none"
    FORMAT = "format"
    STRUCTURAL = "structural"
    SEMANTIC = "semantic"
    GROUNDING = "grounding"
    INVALID = "invalid"
    TOO_SIMPLE = "too_simple"
    INSUFFICIENT_OUTPUT = "insufficient_output"
    EXECUTION_ERROR = "execution_error"
    LOGIC_ERROR = "logic_error"
    QUALITY_ISSUE = "quality_issue"
    INCOMPLETE = "incomplete"
    TEST_FAILED = "test_failed"
    EMPTY_OUTPUT = "empty_output"
    NO_TOOL_CALLS = "no_tool_calls"
    API_ERROR = "api_error"


@dataclass(slots=True)
class TaskExecutionRecord:
    task_id: str
    round_id: int
    solver_id: str
    success: bool
    reward: float
    error_type: ErrorType = ErrorType.NONE
    steps: int = 0
    trace: list[dict[str, Any]] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return to_plain_dict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "TaskExecutionRecord":
        return cls(
            task_id=str(data["task_id"]),
            round_id=int(data["round_id"]),
            solver_id=str(data.get("solver_id", "solver-v0")),
            success=bool(data.get("success", False)),
            reward=float(data.get("reward", 0.0)),
            error_type=ErrorType(data.get("error_type", ErrorType.INVALID.value)),
            steps=int(data.get("steps", 0)),
            trace=list(data.get("trace", [])),
        )
