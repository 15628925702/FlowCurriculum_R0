from __future__ import annotations

from flowcurriculum_r0.schemas import TaskBlueprint


def build_source_pool(
    scored_blueprints: list[tuple[TaskBlueprint, float]], quantile: float = 0.4
) -> list[tuple[TaskBlueprint, float]]:
    if not scored_blueprints:
        return []
    sorted_items = sorted(scored_blueprints, key=lambda item: item[1])
    cutoff = max(1, int(len(sorted_items) * quantile))
    return sorted_items[:cutoff]


def build_frontier_pool(
    scored_blueprints: list[tuple[TaskBlueprint, float]], quantile: float = 0.3
) -> list[tuple[TaskBlueprint, float]]:
    if not scored_blueprints:
        return []
    sorted_items = sorted(scored_blueprints, key=lambda item: item[1], reverse=True)
    cutoff = max(1, int(len(sorted_items) * quantile))
    return sorted_items[:cutoff]
