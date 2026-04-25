from __future__ import annotations

from dataclasses import replace
from itertools import cycle, islice

from flowcurriculum_r0.schemas import TaskBlueprint


def sample_frontier_blueprints(
    frontier_pool: list[tuple[TaskBlueprint, float]], count: int, round_id: int
) -> list[TaskBlueprint]:
    """Return deterministic frontier blueprint samples for the scaffold version."""

    if not frontier_pool or count <= 0:
        return []
    samples = []
    for idx, (blueprint, _) in enumerate(islice(cycle(frontier_pool), count)):
        samples.append(
            replace(
                blueprint,
                task_id=f"flow-bp-r{round_id}-{idx:04d}",
                round_id=round_id,
            )
        )
    return samples
