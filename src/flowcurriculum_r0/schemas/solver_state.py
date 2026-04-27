"""Solver state schema for conditional flow."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from flowcurriculum_r0.schemas.base import to_plain_dict


@dataclass(slots=True)
class SolverState:
    """Solver state h_t for conditional flow v_θ(z, u, h_t)."""

    solver_id: str
    round_id: int

    # Performance metrics
    overall_accuracy: float
    recent_success_rate: float  # Last N tasks

    # Error distribution
    error_counts: dict[str, int]  # error_type -> count

    # Domain/depth performance
    domain_accuracy: dict[str, float]  # domain -> accuracy
    depth_accuracy: dict[str, int]  # call_depth -> accuracy

    # Learning dynamics
    improvement_rate: float  # Accuracy delta from previous round
    saturation_indicator: float  # 0-1, higher = more saturated

    def to_dict(self) -> dict[str, Any]:
        return to_plain_dict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "SolverState":
        return cls(
            solver_id=str(data["solver_id"]),
            round_id=int(data["round_id"]),
            overall_accuracy=float(data.get("overall_accuracy", 0.0)),
            recent_success_rate=float(data.get("recent_success_rate", 0.0)),
            error_counts=dict(data.get("error_counts", {})),
            domain_accuracy=dict(data.get("domain_accuracy", {})),
            depth_accuracy=dict(data.get("depth_accuracy", {})),
            improvement_rate=float(data.get("improvement_rate", 0.0)),
            saturation_indicator=float(data.get("saturation_indicator", 0.0)),
        )

    def to_features(self) -> list[float]:
        """Convert to feature vector for flow model."""
        features = [
            self.overall_accuracy,
            self.recent_success_rate,
            self.improvement_rate,
            self.saturation_indicator,
        ]
        # Add error distribution (top 3 error types)
        error_total = sum(self.error_counts.values()) or 1
        error_rates = sorted(
            [(count / error_total, etype) for etype, count in self.error_counts.items()],
            reverse=True
        )[:3]
        features.extend([rate for rate, _ in error_rates])
        while len(features) < 7:  # Pad to 7 features
            features.append(0.0)
        return features
