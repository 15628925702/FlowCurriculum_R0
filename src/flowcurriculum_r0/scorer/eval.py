from __future__ import annotations

import math

from flowcurriculum_r0.schemas import DifficultyFeatureRecord, DifficultyLabelRecord


def evaluate_predictions(
    features: list[DifficultyFeatureRecord],
    labels: list[DifficultyLabelRecord],
    predictions: list[float],
) -> dict[str, float]:
    label_by_task = {label.task_id: label for label in labels}
    pairs = [
        (feature, prediction, label_by_task[feature.task_id])
        for feature, prediction in zip(features, predictions, strict=True)
        if feature.task_id in label_by_task
    ]
    if not pairs:
        return {
            "count": 0.0,
            "mse": 0.0,
            "rank_correlation": 0.0,
            "bucket_gain_correlation": 0.0,
        }
    errors = [(prediction - label.delayed_gain) ** 2 for _, prediction, label in pairs]
    return {
        "count": float(len(pairs)),
        "mse": sum(errors) / len(errors),
        "rank_correlation": spearman_correlation(
            [prediction for _, prediction, _ in pairs],
            [label.delayed_gain for _, _, label in pairs],
        ),
        "bucket_gain_correlation": spearman_correlation(
            [prediction for _, prediction, _ in pairs],
            [label.bucket_gain for _, _, label in pairs],
        ),
    }


def spearman_correlation(xs: list[float], ys: list[float]) -> float:
    if len(xs) != len(ys) or not xs:
        return 0.0
    x_ranks = _ranks(xs)
    y_ranks = _ranks(ys)
    return _pearson(x_ranks, y_ranks)


def _ranks(values: list[float]) -> list[float]:
    sorted_pairs = sorted(enumerate(values), key=lambda item: item[1])
    ranks = [0.0 for _ in values]
    idx = 0
    while idx < len(sorted_pairs):
        end = idx + 1
        while end < len(sorted_pairs) and sorted_pairs[end][1] == sorted_pairs[idx][1]:
            end += 1
        rank = (idx + end - 1) / 2.0
        for original_idx, _ in sorted_pairs[idx:end]:
            ranks[original_idx] = rank
        idx = end
    return ranks


def _pearson(xs: list[float], ys: list[float]) -> float:
    mean_x = sum(xs) / len(xs)
    mean_y = sum(ys) / len(ys)
    numerator = sum((x - mean_x) * (y - mean_y) for x, y in zip(xs, ys, strict=True))
    denom_x = math.sqrt(sum((x - mean_x) ** 2 for x in xs))
    denom_y = math.sqrt(sum((y - mean_y) ** 2 for y in ys))
    denominator = denom_x * denom_y
    if denominator == 0:
        return 0.0
    return numerator / denominator
