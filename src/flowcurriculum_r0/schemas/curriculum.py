from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from flowcurriculum_r0.schemas.base import to_plain_dict


@dataclass(slots=True)
class CurriculumBatchRecord:
    round_id: int
    task_ids: list[str]
    source_stats: dict[str, Any] = field(default_factory=dict)
    frontier_stats: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return to_plain_dict(self)
