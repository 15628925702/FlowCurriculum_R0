from __future__ import annotations

import math
from collections import Counter
from typing import Iterable

from flowcurriculum_r0.schemas import TaskBlueprint


def frontier_alignment(scores: list[float], threshold: float = 0.5) -> float:
    if not scores:
        return 0.0
    return sum(score >= threshold for score in scores) / len(scores)


def coverage_entropy(blueprints: list[TaskBlueprint]) -> float:
    if not blueprints:
        return 0.0
    counts = Counter(blueprint.domain for blueprint in blueprints)
    total = sum(counts.values())
    return -sum((count / total) * math.log(count / total) for count in counts.values())


def sampler_comparison_explanation(frontier_summary: dict, flow_summary: dict) -> dict:
    frontier_ids = set(frontier_summary["sample_task_ids"])
    flow_ids = set(flow_summary["sample_task_ids"])
    domain_delta = distribution_delta(
        frontier_summary["domain_distribution"],
        flow_summary["domain_distribution"],
    )
    depth_delta = distribution_delta(
        frontier_summary["call_depth_distribution"],
        flow_summary["call_depth_distribution"],
    )
    menu_delta = distribution_delta(
        frontier_summary["menu_size_distribution"],
        flow_summary["menu_size_distribution"],
    )
    return {
        "sample_id_overlap": len(frontier_ids & flow_ids),
        "sample_id_jaccard": jaccard(frontier_ids, flow_ids),
        "frontier_alignment_delta": (
            flow_summary["frontier_alignment"] - frontier_summary["frontier_alignment"]
        ),
        "coverage_entropy_delta": (
            flow_summary["coverage_entropy"] - frontier_summary["coverage_entropy"]
        ),
        "mean_guidance_shift_delta": (
            flow_summary["trajectory"]["mean_guidance_shift"]
            - frontier_summary["trajectory"]["mean_guidance_shift"]
        ),
        "domain_distribution_delta": domain_delta,
        "call_depth_distribution_delta": depth_delta,
        "menu_size_distribution_delta": menu_delta,
        "primary_difference": primary_sampler_difference(
            domain_delta,
            depth_delta,
            menu_delta,
        ),
    }


def count_distribution(values: Iterable[str]) -> dict[str, int]:
    return dict(sorted(Counter(values).items()))


def distribution_delta(left: dict[str, int], right: dict[str, int]) -> dict[str, int]:
    keys = sorted(set(left) | set(right))
    return {key: int(right.get(key, 0)) - int(left.get(key, 0)) for key in keys}


def jaccard(left: set[str], right: set[str]) -> float:
    if not left and not right:
        return 1.0
    return len(left & right) / len(left | right)


def primary_sampler_difference(
    domain_delta: dict[str, int],
    depth_delta: dict[str, int],
    menu_delta: dict[str, int],
) -> str:
    if any(value != 0 for value in domain_delta.values()):
        return "domain_mix"
    if any(value != 0 for value in depth_delta.values()):
        return "call_depth"
    if any(value != 0 for value in menu_delta.values()):
        return "menu_size"
    return "same_bucket_mix"
