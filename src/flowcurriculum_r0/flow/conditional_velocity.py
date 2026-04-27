"""Conditional velocity field: v_θ(z, u, h_t)."""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

from flowcurriculum_r0.schemas.solver_state import SolverState


class ConditionalVelocityField:
    """MLP velocity field conditioned on blueprint latent z, time u, and solver state h_t."""

    def __init__(self, latent_dim: int = 128, hidden_dim: int = 128, state_dim: int = 7):
        self.latent_dim = latent_dim
        self.hidden_dim = hidden_dim
        self.state_dim = state_dim

        # Input: z (latent_dim) + u (1) + h_t (state_dim)
        input_dim = latent_dim + 1 + state_dim

        # MLP: input -> hidden (ReLU) -> latent_dim output
        w1_scale = math.sqrt(2.0 / input_dim)
        w2_scale = math.sqrt(2.0 / hidden_dim)

        self.weights = {
            "w1": [[_randn() * w1_scale for _ in range(input_dim)] for _ in range(hidden_dim)],
            "b1": [0.0] * hidden_dim,
            "w2": [[_randn() * w2_scale for _ in range(hidden_dim)] for _ in range(latent_dim)],
            "b2": [0.0] * latent_dim,
        }

    def predict(self, z: list[float], u: float, h_t: SolverState | None = None) -> list[float]:
        """Predict velocity v_θ(z, u, h_t)."""
        # Build input
        x = list(z) + [u]
        if h_t is not None:
            x.extend(h_t.to_features())
        else:
            x.extend([0.0] * self.state_dim)

        # Forward pass
        hidden = [max(0.0, _dot(self.weights["w1"][i], x) + self.weights["b1"][i])
                  for i in range(self.hidden_dim)]
        velocity = [_dot(self.weights["w2"][i], hidden) + self.weights["b2"][i]
                    for i in range(self.latent_dim)]

        return velocity

    def save(self, path: str | Path, metadata: dict[str, Any] | None = None) -> None:
        """Save checkpoint."""
        data = {
            "model_type": "conditional_velocity_field",
            "latent_dim": self.latent_dim,
            "hidden_dim": self.hidden_dim,
            "state_dim": self.state_dim,
            "weights": self.weights,
        }
        if metadata:
            data["checkpoint_metadata"] = metadata

        Path(path).parent.mkdir(parents=True, exist_ok=True)
        Path(path).write_text(json.dumps(data, indent=2), encoding="utf-8")

    @classmethod
    def load(cls, path: str | Path) -> "ConditionalVelocityField":
        """Load checkpoint."""
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        if data.get("model_type") != "conditional_velocity_field":
            raise ValueError(f"Expected conditional_velocity_field, got {data.get('model_type')}")

        field = cls(data["latent_dim"], data["hidden_dim"], data["state_dim"])
        field.weights = data["weights"]
        return field


def _randn() -> float:
    """Box-Muller normal random."""
    import random
    u1, u2 = random.random(), random.random()
    return math.sqrt(-2 * math.log(u1)) * math.cos(2 * math.pi * u2)


def _dot(a: list[float], b: list[float]) -> float:
    """Dot product."""
    return sum(x * y for x, y in zip(a, b))
