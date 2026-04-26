from __future__ import annotations

from collections import defaultdict
from itertools import pairwise
import math

from flowcurriculum_r0.flow.linear_velocity import LinearVelocityField, flow_mse
from flowcurriculum_r0.schemas import FlowTrainingRecord, FlowTrajectoryRecord


def split_flow_records_by_pair(
    records: list[FlowTrainingRecord],
    eval_pair_fraction: float = 0.34,
) -> tuple[list[FlowTrainingRecord], list[FlowTrainingRecord]]:
    if not records:
        return [], []
    pair_ids = sorted({record.pair_id for record in records})
    if len(pair_ids) < 2:
        return records, []
    eval_count = max(1, round(len(pair_ids) * eval_pair_fraction))
    eval_count = min(eval_count, len(pair_ids) - 1)
    eval_pair_ids = set(pair_ids[-eval_count:])
    train_records = [record for record in records if record.pair_id not in eval_pair_ids]
    eval_records = [record for record in records if record.pair_id in eval_pair_ids]
    if not train_records or not eval_records:
        return records, []
    return train_records, eval_records


def flow_diagnostics(
    records: list[FlowTrainingRecord],
    predictions: list[list[float]],
) -> dict[str, float]:
    if not records:
        return {
            "count": 0.0,
            "mse": 0.0,
            "mean_velocity_norm": 0.0,
            "max_velocity_norm": 0.0,
            "mean_target_velocity_norm": 0.0,
            "mean_velocity_error_norm": 0.0,
            "mean_smoothness": 0.0,
            "max_smoothness": 0.0,
        }
    velocity_norms = [_vector_norm(prediction) for prediction in predictions]
    target_norms = [_vector_norm(record.target_velocity) for record in records]
    error_norms = [
        _vector_norm(_subtract(prediction, record.target_velocity))
        for record, prediction in zip(records, predictions, strict=True)
    ]
    smoothness = _smoothness_by_pair(records, predictions)
    return {
        "count": float(len(records)),
        "mse": flow_mse(records, predictions),
        "mean_velocity_norm": _mean(velocity_norms),
        "max_velocity_norm": max(velocity_norms) if velocity_norms else 0.0,
        "mean_target_velocity_norm": _mean(target_norms),
        "mean_velocity_error_norm": _mean(error_norms),
        "mean_smoothness": _mean(smoothness),
        "max_smoothness": max(smoothness) if smoothness else 0.0,
    }


def build_flow_trajectory_records(
    records: list[FlowTrainingRecord],
    velocity_field: LinearVelocityField,
    split: str = "all",
) -> list[FlowTrajectoryRecord]:
    predictions = velocity_field.predict_many(records)
    next_delta_by_sample = _next_velocity_delta_by_sample(records, predictions)
    trajectory_records = []
    for idx, (record, prediction) in enumerate(zip(records, predictions, strict=True)):
        error = _subtract(prediction, record.target_velocity)
        trajectory_records.append(
            FlowTrajectoryRecord(
                trajectory_id=f"traj-{split}-{idx:04d}",
                sample_id=record.sample_id,
                pair_id=record.pair_id,
                round_id=record.round_id,
                split=split,
                u=record.u,
                z_u=record.z_u,
                predicted_velocity=prediction,
                target_velocity=record.target_velocity,
                velocity_norm=_vector_norm(prediction),
                target_velocity_norm=_vector_norm(record.target_velocity),
                velocity_error_norm=_vector_norm(error),
                next_velocity_delta_norm=next_delta_by_sample.get(record.sample_id, 0.0),
            )
        )
    return trajectory_records


def _smoothness_by_pair(
    records: list[FlowTrainingRecord],
    predictions: list[list[float]],
) -> list[float]:
    grouped: dict[str, list[tuple[FlowTrainingRecord, list[float]]]] = defaultdict(list)
    for record, prediction in zip(records, predictions, strict=True):
        grouped[record.pair_id].append((record, prediction))
    smoothness = []
    for rows in grouped.values():
        ordered = sorted(rows, key=lambda row: row[0].u)
        for (_, left_prediction), (_, right_prediction) in pairwise(ordered):
            smoothness.append(_vector_norm(_subtract(right_prediction, left_prediction)))
    return smoothness


def _next_velocity_delta_by_sample(
    records: list[FlowTrainingRecord],
    predictions: list[list[float]],
) -> dict[str, float]:
    grouped: dict[str, list[tuple[FlowTrainingRecord, list[float]]]] = defaultdict(list)
    for record, prediction in zip(records, predictions, strict=True):
        grouped[record.pair_id].append((record, prediction))
    next_delta = {}
    for rows in grouped.values():
        ordered = sorted(rows, key=lambda row: row[0].u)
        for (left_record, left_prediction), (_, right_prediction) in pairwise(ordered):
            next_delta[left_record.sample_id] = _vector_norm(
                _subtract(right_prediction, left_prediction)
            )
        if ordered:
            next_delta[ordered[-1][0].sample_id] = 0.0
    return next_delta


def _mean(values: list[float]) -> float:
    return sum(values) / len(values) if values else 0.0


def _subtract(left: list[float], right: list[float]) -> list[float]:
    return [a - b for a, b in zip(left, right, strict=True)]


def _vector_norm(vector: list[float]) -> float:
    return math.sqrt(sum(value * value for value in vector))
