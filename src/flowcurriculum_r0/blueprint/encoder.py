from __future__ import annotations

import hashlib
from dataclasses import fields

from flowcurriculum_r0.schemas import TaskBlueprint

NUMERIC_FIELDS = [
    "menu_size",
    "gold_call_count",
    "call_depth",
    "dependency_density",
    "cross_tool_coupling",
    "parameter_graph_width",
    "query_length",
    "constraint_count",
    "lexical_specificity",
    "ambiguity_indicator",
    "grounding_score",
    "parser_robustness",
    "semantic_fragility",
    "repairability",
]


class BlueprintEncoder:
    """Deterministic lightweight encoder for the first scaffold version."""

    def __init__(self, latent_dim: int = 16):
        if latent_dim < len(NUMERIC_FIELDS) + 2:
            raise ValueError("latent_dim must leave room for numeric and categorical fields")
        self.latent_dim = latent_dim
        self._field_names = {field.name for field in fields(TaskBlueprint)}

    def encode(self, blueprint: TaskBlueprint) -> list[float]:
        vector = [float(getattr(blueprint, field)) for field in NUMERIC_FIELDS]
        vector.append(_hash_to_unit_float(blueprint.domain))
        vector.append(_hash_to_unit_float(blueprint.context_type))
        while len(vector) < self.latent_dim:
            vector.append(0.0)
        return vector[: self.latent_dim]

    def encode_many(self, blueprints: list[TaskBlueprint]) -> list[list[float]]:
        return [self.encode(blueprint) for blueprint in blueprints]


def _hash_to_unit_float(value: str) -> float:
    digest = hashlib.sha256(value.encode("utf-8")).hexdigest()
    return int(digest[:8], 16) / 0xFFFFFFFF
