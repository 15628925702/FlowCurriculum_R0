"""Mixed embedding + MLP blueprint encoder as specified in design doc."""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

from flowcurriculum_r0.schemas.blueprint import TaskBlueprint

CATEGORICAL_FIELDS = ["domain", "context_type"]
CONTINUOUS_FIELDS = [
    "menu_size", "gold_call_count", "call_depth", "dependency_density",
    "cross_tool_coupling", "parameter_graph_width", "query_length",
    "constraint_count", "lexical_specificity", "ambiguity_indicator",
    "grounding_score", "parser_robustness", "semantic_fragility", "repairability"
]


class MLPBlueprintEncoder:
    """Mixed embedding + MLP encoder: discrete embedding + continuous MLP -> p=128 latent."""

    def __init__(self, latent_dim: int = 128, embed_dim: int = 16, hidden_dim: int = 64):
        self.latent_dim = latent_dim
        self.embed_dim = embed_dim
        self.hidden_dim = hidden_dim
        self.vocab: dict[str, dict[str, int]] = {field: {} for field in CATEGORICAL_FIELDS}
        self.weights = self._init_weights()

    def _init_weights(self) -> dict[str, Any]:
        """Initialize weights with Xavier/He initialization."""
        n_continuous = len(CONTINUOUS_FIELDS)
        n_embed_total = len(CATEGORICAL_FIELDS) * self.embed_dim
        input_dim = n_continuous + n_embed_total

        # MLP: input -> hidden -> latent
        w1_scale = math.sqrt(2.0 / input_dim)
        w2_scale = math.sqrt(2.0 / self.hidden_dim)

        return {
            "embeddings": {field: {} for field in CATEGORICAL_FIELDS},
            "w1": [[_randn() * w1_scale for _ in range(input_dim)] for _ in range(self.hidden_dim)],
            "b1": [0.0] * self.hidden_dim,
            "w2": [[_randn() * w2_scale for _ in range(self.hidden_dim)] for _ in range(self.latent_dim)],
            "b2": [0.0] * self.latent_dim,
        }

    def fit_vocab(self, blueprints: list[TaskBlueprint]) -> None:
        """Build vocabulary from training blueprints."""
        for field in CATEGORICAL_FIELDS:
            values = sorted(set(getattr(bp, field) for bp in blueprints))
            self.vocab[field] = {val: idx for idx, val in enumerate(values)}
            # Initialize embeddings
            for val in values:
                self.weights["embeddings"][field][val] = [_randn() * 0.1 for _ in range(self.embed_dim)]

    def encode(self, blueprint: TaskBlueprint) -> list[float]:
        """Encode single blueprint to latent vector."""
        # Continuous features
        continuous = [float(getattr(blueprint, field)) for field in CONTINUOUS_FIELDS]

        # Categorical embeddings
        embeddings = []
        for field in CATEGORICAL_FIELDS:
            val = getattr(blueprint, field)
            if val in self.weights["embeddings"][field]:
                embeddings.extend(self.weights["embeddings"][field][val])
            else:
                embeddings.extend([0.0] * self.embed_dim)

        # Concatenate
        x = continuous + embeddings

        # MLP forward: x -> hidden (ReLU) -> latent
        hidden = [max(0.0, _dot(self.weights["w1"][i], x) + self.weights["b1"][i])
                  for i in range(self.hidden_dim)]
        latent = [_dot(self.weights["w2"][i], hidden) + self.weights["b2"][i]
                  for i in range(self.latent_dim)]

        return latent

    def encode_many(self, blueprints: list[TaskBlueprint]) -> list[list[float]]:
        """Encode multiple blueprints."""
        return [self.encode(bp) for bp in blueprints]

    def save(self, path: str | Path) -> None:
        """Save encoder checkpoint."""
        Path(path).write_text(json.dumps({
            "latent_dim": self.latent_dim,
            "embed_dim": self.embed_dim,
            "hidden_dim": self.hidden_dim,
            "vocab": self.vocab,
            "weights": self.weights,
        }, indent=2))

    @classmethod
    def load(cls, path: str | Path) -> "MLPBlueprintEncoder":
        """Load encoder checkpoint."""
        data = json.loads(Path(path).read_text())
        encoder = cls(data["latent_dim"], data["embed_dim"], data["hidden_dim"])
        encoder.vocab = data["vocab"]
        encoder.weights = data["weights"]
        return encoder


def _randn() -> float:
    """Simple Box-Muller normal random."""
    import random
    u1, u2 = random.random(), random.random()
    return math.sqrt(-2 * math.log(u1)) * math.cos(2 * math.pi * u2)


def _dot(a: list[float], b: list[float]) -> float:
    """Dot product."""
    return sum(x * y for x, y in zip(a, b))
