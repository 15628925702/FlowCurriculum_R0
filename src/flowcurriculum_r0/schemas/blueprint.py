from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from flowcurriculum_r0.schemas.base import to_plain_dict


@dataclass(slots=True)
class TaskBlueprint:
    task_id: str
    round_id: int
    domain: str
    context_type: str
    menu_size: int
    gold_call_count: int
    call_depth: int
    dependency_density: float
    cross_tool_coupling: float
    parameter_graph_width: int
    query_length: int
    constraint_count: int
    lexical_specificity: float
    ambiguity_indicator: float
    grounding_score: float
    parser_robustness: float
    semantic_fragility: float
    repairability: float

    def to_dict(self) -> dict[str, Any]:
        return to_plain_dict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "TaskBlueprint":
        return cls(
            task_id=str(data["task_id"]),
            round_id=int(data["round_id"]),
            domain=str(data.get("domain", "unknown")),
            context_type=str(data.get("context_type", "synthetic")),
            menu_size=int(data.get("menu_size", 0)),
            gold_call_count=int(data.get("gold_call_count", 0)),
            call_depth=int(data.get("call_depth", 0)),
            dependency_density=float(data.get("dependency_density", 0.0)),
            cross_tool_coupling=float(data.get("cross_tool_coupling", 0.0)),
            parameter_graph_width=int(data.get("parameter_graph_width", 0)),
            query_length=int(data.get("query_length", 0)),
            constraint_count=int(data.get("constraint_count", 0)),
            lexical_specificity=float(data.get("lexical_specificity", 0.0)),
            ambiguity_indicator=float(data.get("ambiguity_indicator", 0.0)),
            grounding_score=float(data.get("grounding_score", 0.0)),
            parser_robustness=float(data.get("parser_robustness", 0.0)),
            semantic_fragility=float(data.get("semantic_fragility", 0.0)),
            repairability=float(data.get("repairability", 0.0)),
        )
