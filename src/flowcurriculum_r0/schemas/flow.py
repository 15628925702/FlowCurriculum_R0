from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from flowcurriculum_r0.schemas.base import to_plain_dict


@dataclass(slots=True)
class LatentPairRecord:
    pair_id: str
    round_id: int
    source_task_id: str
    frontier_task_id: str
    source_score: float
    frontier_score: float
    cost: float
    pairing_type: str
    z0: list[float]
    z1: list[float]

    def to_dict(self) -> dict[str, Any]:
        return to_plain_dict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "LatentPairRecord":
        return cls(
            pair_id=str(data["pair_id"]),
            round_id=int(data["round_id"]),
            source_task_id=str(data["source_task_id"]),
            frontier_task_id=str(data["frontier_task_id"]),
            source_score=float(data.get("source_score", 0.0)),
            frontier_score=float(data.get("frontier_score", 0.0)),
            cost=float(data.get("cost", 0.0)),
            pairing_type=str(data.get("pairing_type", "nearest")),
            z0=[float(item) for item in data.get("z0", [])],
            z1=[float(item) for item in data.get("z1", [])],
        )


@dataclass(slots=True)
class FlowTrainingRecord:
    sample_id: str
    pair_id: str
    round_id: int
    u: float
    z_u: list[float]
    target_velocity: list[float]

    def to_dict(self) -> dict[str, Any]:
        return to_plain_dict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "FlowTrainingRecord":
        return cls(
            sample_id=str(data["sample_id"]),
            pair_id=str(data["pair_id"]),
            round_id=int(data["round_id"]),
            u=float(data.get("u", 0.0)),
            z_u=[float(item) for item in data.get("z_u", [])],
            target_velocity=[float(item) for item in data.get("target_velocity", [])],
        )


@dataclass(slots=True)
class FlowTrajectoryRecord:
    trajectory_id: str
    sample_id: str
    pair_id: str
    round_id: int
    split: str
    u: float
    z_u: list[float]
    predicted_velocity: list[float]
    target_velocity: list[float]
    velocity_norm: float
    target_velocity_norm: float
    velocity_error_norm: float
    next_velocity_delta_norm: float

    def to_dict(self) -> dict[str, Any]:
        return to_plain_dict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "FlowTrajectoryRecord":
        return cls(
            trajectory_id=str(data["trajectory_id"]),
            sample_id=str(data["sample_id"]),
            pair_id=str(data["pair_id"]),
            round_id=int(data["round_id"]),
            split=str(data.get("split", "all")),
            u=float(data.get("u", 0.0)),
            z_u=[float(item) for item in data.get("z_u", [])],
            predicted_velocity=[float(item) for item in data.get("predicted_velocity", [])],
            target_velocity=[float(item) for item in data.get("target_velocity", [])],
            velocity_norm=float(data.get("velocity_norm", 0.0)),
            target_velocity_norm=float(data.get("target_velocity_norm", 0.0)),
            velocity_error_norm=float(data.get("velocity_error_norm", 0.0)),
            next_velocity_delta_norm=float(data.get("next_velocity_delta_norm", 0.0)),
        )
