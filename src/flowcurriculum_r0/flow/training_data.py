from __future__ import annotations

from flowcurriculum_r0.schemas import FlowTrainingRecord, LatentPairRecord


def build_flow_training_records(
    pairs: list[LatentPairRecord],
    steps_per_pair: int = 3,
) -> list[FlowTrainingRecord]:
    if steps_per_pair <= 0:
        raise ValueError("steps_per_pair must be positive")
    records = []
    for pair in pairs:
        velocity = _subtract(pair.z1, pair.z0)
        for step in range(steps_per_pair):
            u = (step + 1) / (steps_per_pair + 1)
            z_u = _interpolate(pair.z0, pair.z1, u)
            records.append(
                FlowTrainingRecord(
                    sample_id=f"{pair.pair_id}-u{step:02d}",
                    pair_id=pair.pair_id,
                    round_id=pair.round_id,
                    u=u,
                    z_u=z_u,
                    target_velocity=velocity,
                )
            )
    return records


def _interpolate(z0: list[float], z1: list[float], u: float) -> list[float]:
    _validate_same_dim(z0, z1)
    return [(1.0 - u) * left + u * right for left, right in zip(z0, z1, strict=True)]


def _subtract(z1: list[float], z0: list[float]) -> list[float]:
    _validate_same_dim(z0, z1)
    return [right - left for left, right in zip(z0, z1, strict=True)]


def _validate_same_dim(left: list[float], right: list[float]) -> None:
    if len(left) != len(right):
        raise ValueError("Latent vectors must have the same dimension")
