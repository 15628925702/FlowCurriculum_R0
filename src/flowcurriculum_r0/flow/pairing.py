from __future__ import annotations

from collections import Counter

from flowcurriculum_r0.blueprint import BlueprintEncoder
from flowcurriculum_r0.schemas import LatentPairRecord, TaskBlueprint


def nearest_pairing(
    source_pool: list[tuple[TaskBlueprint, float]],
    frontier_pool: list[tuple[TaskBlueprint, float]],
    encoder: BlueprintEncoder,
    round_id: int,
) -> list[LatentPairRecord]:
    if not source_pool or not frontier_pool:
        return []

    frontier_vectors = [
        (frontier, score, encoder.encode(frontier)) for frontier, score in frontier_pool
    ]
    pairs = []
    for idx, (source, source_score) in enumerate(source_pool):
        z0 = encoder.encode(source)
        frontier, frontier_score, z1 = min(
            frontier_vectors,
            key=lambda item: euclidean_distance(z0, item[2]),
        )
        cost = euclidean_distance(z0, z1)
        pairs.append(
            LatentPairRecord(
                pair_id=f"pair-r{round_id}-{idx:04d}",
                round_id=round_id,
                source_task_id=source.task_id,
                frontier_task_id=frontier.task_id,
                source_score=source_score,
                frontier_score=frontier_score,
                cost=cost,
                pairing_type="nearest",
                z0=z0,
                z1=z1,
            )
        )
    return pairs


def diversity_aware_pairing(
    source_pool: list[tuple[TaskBlueprint, float]],
    frontier_pool: list[tuple[TaskBlueprint, float]],
    encoder: BlueprintEncoder,
    round_id: int,
    diversity_weight: float = 1.0,
) -> list[LatentPairRecord]:
    if not source_pool or not frontier_pool:
        return []

    frontier_vectors = [
        (frontier, score, encoder.encode(frontier)) for frontier, score in frontier_pool
    ]
    pairs = []
    matched_domains: Counter[str] = Counter()
    matched_depths: Counter[int] = Counter()

    for idx, (source, source_score) in enumerate(source_pool):
        z0 = encoder.encode(source)
        frontier, frontier_score, z1 = min(
            frontier_vectors,
            key=lambda item: _adjusted_cost(
                z0, item[0], item[2], matched_domains, matched_depths, diversity_weight
            ),
        )
        matched_domains[frontier.domain] += 1
        matched_depths[frontier.call_depth] += 1
        cost = euclidean_distance(z0, z1)
        pairs.append(
            LatentPairRecord(
                pair_id=f"pair-r{round_id}-{idx:04d}",
                round_id=round_id,
                source_task_id=source.task_id,
                frontier_task_id=frontier.task_id,
                source_score=source_score,
                frontier_score=frontier_score,
                cost=cost,
                pairing_type="diversity_aware",
                z0=z0,
                z1=z1,
            )
        )
    return pairs


def _adjusted_cost(
    z0: list[float],
    frontier: TaskBlueprint,
    z1: list[float],
    matched_domains: Counter[str],
    matched_depths: Counter[int],
    diversity_weight: float,
) -> float:
    distance = euclidean_distance(z0, z1)
    domain_penalty = matched_domains[frontier.domain] * diversity_weight
    depth_penalty = matched_depths[frontier.call_depth] * diversity_weight * 0.5
    return distance + domain_penalty + depth_penalty


def euclidean_distance(left: list[float], right: list[float]) -> float:
    if len(left) != len(right):
        raise ValueError("Vectors must have the same dimension")
    return sum((a - b) ** 2 for a, b in zip(left, right, strict=True)) ** 0.5
