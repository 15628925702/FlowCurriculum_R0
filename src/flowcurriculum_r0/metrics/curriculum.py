from __future__ import annotations

import math
from collections import Counter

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
