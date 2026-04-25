from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from flowcurriculum_r0.schemas.base import to_plain_dict


@dataclass(slots=True)
class SolverStateSummary:
    round_id: int
    overall_accuracy: float
    bucket_accuracy: dict[str, float] = field(default_factory=dict)
    error_histogram: dict[str, int] = field(default_factory=dict)
    coverage_gaps: dict[str, float] = field(default_factory=dict)
    tool_depth_weakness: dict[str, float] = field(default_factory=dict)
    loss_trend: list[float] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return to_plain_dict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "SolverStateSummary":
        return cls(
            round_id=int(data["round_id"]),
            overall_accuracy=float(data.get("overall_accuracy", 0.0)),
            bucket_accuracy={str(k): float(v) for k, v in data.get("bucket_accuracy", {}).items()},
            error_histogram={str(k): int(v) for k, v in data.get("error_histogram", {}).items()},
            coverage_gaps={str(k): float(v) for k, v in data.get("coverage_gaps", {}).items()},
            tool_depth_weakness={str(k): float(v) for k, v in data.get("tool_depth_weakness", {}).items()},
            loss_trend=[float(v) for v in data.get("loss_trend", [])],
        )
