from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from flowcurriculum_r0.schemas.base import to_plain_dict


@dataclass(slots=True)
class DifficultyFeatureRecord:
    task_id: str
    round_id: int
    domain: str
    pass_k: float
    prediction_entropy: float
    self_consistency: float
    semantic_judge_score: float
    error_type: str
    novelty_score: float
    repairability: float
    risk_score: float
    query_length: int
    call_depth: int
    dependency_density: float
    solver_domain_accuracy: float
    solver_overall_accuracy: float

    def to_dict(self) -> dict[str, Any]:
        return to_plain_dict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "DifficultyFeatureRecord":
        return cls(
            task_id=str(data["task_id"]),
            round_id=int(data["round_id"]),
            domain=str(data.get("domain", "unknown")),
            pass_k=float(data.get("pass_k", 0.0)),
            prediction_entropy=float(data.get("prediction_entropy", 0.0)),
            self_consistency=float(data.get("self_consistency", 0.0)),
            semantic_judge_score=float(data.get("semantic_judge_score", 0.0)),
            error_type=str(data.get("error_type", "invalid")),
            novelty_score=float(data.get("novelty_score", 0.0)),
            repairability=float(data.get("repairability", 0.0)),
            risk_score=float(data.get("risk_score", 0.0)),
            query_length=int(data.get("query_length", 0)),
            call_depth=int(data.get("call_depth", 0)),
            dependency_density=float(data.get("dependency_density", 0.0)),
            solver_domain_accuracy=float(data.get("solver_domain_accuracy", 0.0)),
            solver_overall_accuracy=float(data.get("solver_overall_accuracy", 0.0)),
        )


@dataclass(slots=True)
class DifficultyLabelRecord:
    task_id: str
    round_id: int
    domain: str
    delayed_gain: float
    bucket_gain: float
    invalid_delta: float
    semantic_fix_delta: float

    def to_dict(self) -> dict[str, Any]:
        return to_plain_dict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "DifficultyLabelRecord":
        return cls(
            task_id=str(data["task_id"]),
            round_id=int(data["round_id"]),
            domain=str(data.get("domain", "unknown")),
            delayed_gain=float(data.get("delayed_gain", 0.0)),
            bucket_gain=float(data.get("bucket_gain", 0.0)),
            invalid_delta=float(data.get("invalid_delta", 0.0)),
            semantic_fix_delta=float(data.get("semantic_fix_delta", 0.0)),
        )
