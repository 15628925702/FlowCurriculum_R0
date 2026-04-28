"""Curriculum-facing wrapper around the repository's deterministic blueprint encoder."""
from __future__ import annotations

from typing import Any

from flowcurriculum_r0.blueprint.encoder import BlueprintEncoder as DeterministicBlueprintEncoder
from flowcurriculum_r0.schemas.blueprint import TaskBlueprint


class BlueprintEncoder:
    """Stable blueprint encoder used by the end-to-end curriculum loop."""

    def __init__(self, latent_dim: int = 128):
        self.latent_dim = latent_dim
        self._encoder = DeterministicBlueprintEncoder(latent_dim=latent_dim)

    def encode(self, blueprint: dict[str, Any] | TaskBlueprint) -> list[float]:
        normalized = _coerce_blueprint(blueprint)
        return self._encoder.encode(normalized)

    def batch_encode(self, blueprints: list[dict[str, Any] | TaskBlueprint]) -> list[list[float]]:
        return [self.encode(blueprint) for blueprint in blueprints]


def _coerce_blueprint(blueprint: dict[str, Any] | TaskBlueprint) -> TaskBlueprint:
    if isinstance(blueprint, TaskBlueprint):
        return blueprint
    if hasattr(blueprint, "to_dict"):
        blueprint = blueprint.to_dict()
    return TaskBlueprint.from_dict(dict(blueprint))
