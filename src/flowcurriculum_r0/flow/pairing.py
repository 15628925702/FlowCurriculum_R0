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
    matched_menu_sizes: Counter[int] = Counter()
    matched_constraint_counts: Counter[int] = Counter()

    for idx, (source, source_score) in enumerate(source_pool):
        z0 = encoder.encode(source)
        frontier, frontier_score, z1 = min(
            frontier_vectors,
            key=lambda item: _adjusted_cost(
                z0, item[0], item[2], matched_domains, matched_depths,
                matched_menu_sizes, matched_constraint_counts, diversity_weight
            ),
        )
        matched_domains[frontier.domain] += 1
        matched_depths[frontier.call_depth] += 1
        matched_menu_sizes[frontier.menu_size] += 1
        matched_constraint_counts[frontier.constraint_count] += 1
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


def ot_pairing(
    source_pool: list[tuple[TaskBlueprint, float]],
    frontier_pool: list[tuple[TaskBlueprint, float]],
    encoder: BlueprintEncoder,
    round_id: int,
) -> list[LatentPairRecord]:
    if not source_pool or not frontier_pool:
        return []

    from scipy.optimize import linear_sum_assignment

    source_vectors = [(source, score, encoder.encode(source)) for source, score in source_pool]
    frontier_vectors = [(frontier, score, encoder.encode(frontier)) for frontier, score in frontier_pool]

    n_source = len(source_vectors)
    n_frontier = len(frontier_vectors)
    n = max(n_source, n_frontier)

    cost_matrix = [[0.0 for _ in range(n)] for _ in range(n)]
    max_cost = 0.0
    for i in range(n_source):
        for j in range(n_frontier):
            cost = euclidean_distance(source_vectors[i][2], frontier_vectors[j][2])
            cost_matrix[i][j] = cost
            max_cost = max(max_cost, cost)

    padding_cost = max_cost * 2.0 if max_cost > 0 else 1.0
    for i in range(n_source, n):
        for j in range(n):
            cost_matrix[i][j] = padding_cost
    for i in range(n):
        for j in range(n_frontier, n):
            cost_matrix[i][j] = padding_cost

    row_ind, col_ind = linear_sum_assignment(cost_matrix)

    pairs = []
    for idx, (i, j) in enumerate(zip(row_ind, col_ind, strict=True)):
        if i < n_source and j < n_frontier:
            source, source_score, z0 = source_vectors[i]
            frontier, frontier_score, z1 = frontier_vectors[j]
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
                    pairing_type="ot",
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
    matched_menu_sizes: Counter[int],
    matched_constraint_counts: Counter[int],
    diversity_weight: float,
) -> float:
    distance = euclidean_distance(z0, z1)
    domain_penalty = matched_domains[frontier.domain] * diversity_weight
    depth_penalty = matched_depths[frontier.call_depth] * diversity_weight * 0.5
    menu_penalty = matched_menu_sizes[frontier.menu_size] * diversity_weight * 0.3
    constraint_penalty = matched_constraint_counts[frontier.constraint_count] * diversity_weight * 0.2
    return distance + domain_penalty + depth_penalty + menu_penalty + constraint_penalty


def euclidean_distance(left: list[float], right: list[float]) -> float:
    if len(left) != len(right):
        raise ValueError("Vectors must have the same dimension")
    return sum((a - b) ** 2 for a, b in zip(left, right, strict=True)) ** 0.5
