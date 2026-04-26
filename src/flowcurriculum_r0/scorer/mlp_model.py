from __future__ import annotations

import json
import numpy as np
from dataclasses import dataclass
from pathlib import Path

from flowcurriculum_r0.schemas import DifficultyFeatureRecord


@dataclass(slots=True)
class MLPDifficultyScorer:
    input_dim: int
    hidden_dims: tuple[int, ...]
    weights: tuple[np.ndarray, ...]
    biases: tuple[np.ndarray, ...]
    feature_mean: np.ndarray
    feature_std: np.ndarray
    checkpoint_metadata: dict | None = None

    @classmethod
    def fit(
        cls,
        features: list[DifficultyFeatureRecord],
        labels: list[float],
        hidden_dims: tuple[int, ...] = (64, 64),
        epochs: int = 500,
        learning_rate: float = 0.001,
        l2: float = 0.0001,
    ) -> "MLPDifficultyScorer":
        if not features or not labels or len(features) != len(labels):
            raise ValueError("Features and labels must be non-empty and same length")

        x_rows = np.array([_feature_vector(f) for f in features], dtype=np.float64)
        y_rows = np.array(labels, dtype=np.float64).reshape(-1, 1)

        feature_mean = x_rows.mean(axis=0)
        feature_std = x_rows.std(axis=0) + 1e-8
        x_normalized = (x_rows - feature_mean) / feature_std

        input_dim = x_normalized.shape[1]
        layer_dims = (input_dim,) + hidden_dims + (1,)

        weights = []
        biases = []
        for i in range(len(layer_dims) - 1):
            w = np.random.randn(layer_dims[i], layer_dims[i + 1]) * 0.01
            b = np.zeros(layer_dims[i + 1])
            weights.append(w)
            biases.append(b)

        for _ in range(epochs):
            activations = [x_normalized]
            for w, b in zip(weights[:-1], biases[:-1], strict=True):
                z = activations[-1] @ w + b
                activations.append(np.maximum(0, z))
            output = activations[-1] @ weights[-1] + biases[-1]

            loss_grad = (output - y_rows) / len(y_rows)

            grad_w = []
            grad_b = []
            delta = loss_grad
            for i in range(len(weights) - 1, -1, -1):
                grad_w.insert(0, activations[i].T @ delta + l2 * weights[i])
                grad_b.insert(0, delta.sum(axis=0))
                if i > 0:
                    delta = (delta @ weights[i].T) * (activations[i] > 0)

            for i in range(len(weights)):
                weights[i] -= learning_rate * grad_w[i]
                biases[i] -= learning_rate * grad_b[i]

        return cls(
            input_dim=input_dim,
            hidden_dims=hidden_dims,
            weights=tuple(weights),
            biases=tuple(biases),
            feature_mean=feature_mean,
            feature_std=feature_std,
        )

    def predict(self, feature: DifficultyFeatureRecord) -> float:
        x = np.array(_feature_vector(feature), dtype=np.float64)
        x_normalized = (x - self.feature_mean) / self.feature_std
        for w, b in zip(self.weights[:-1], self.biases[:-1], strict=True):
            x_normalized = np.maximum(0, x_normalized @ w + b)
        output = x_normalized @ self.weights[-1] + self.biases[-1]
        return float(output[0])

    def save(self, path: str | Path) -> None:
        target = Path(path)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps(self.to_dict(), indent=2), encoding="utf-8")

    def to_dict(self) -> dict:
        return {
            "model_type": "mlp_difficulty_scorer",
            "input_dim": self.input_dim,
            "hidden_dims": list(self.hidden_dims),
            "weights": [w.tolist() for w in self.weights],
            "biases": [b.tolist() for b in self.biases],
            "feature_mean": self.feature_mean.tolist(),
            "feature_std": self.feature_std.tolist(),
            "checkpoint_metadata": self.checkpoint_metadata,
        }

    @classmethod
    def load(cls, path: str | Path) -> "MLPDifficultyScorer":
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        if data.get("model_type") != "mlp_difficulty_scorer":
            raise ValueError(f"Unsupported model type: {data.get('model_type')}")
        return cls(
            input_dim=int(data["input_dim"]),
            hidden_dims=tuple(int(d) for d in data["hidden_dims"]),
            weights=tuple(np.array(w, dtype=np.float64) for w in data["weights"]),
            biases=tuple(np.array(b, dtype=np.float64) for b in data["biases"]),
            feature_mean=np.array(data["feature_mean"], dtype=np.float64),
            feature_std=np.array(data["feature_std"], dtype=np.float64),
            checkpoint_metadata=data.get("checkpoint_metadata"),
        )


def _feature_vector(feature: DifficultyFeatureRecord) -> list[float]:
    return [
        feature.pass_k,
        feature.prediction_entropy,
        feature.self_consistency,
        feature.semantic_judge_score,
        feature.novelty_score,
        feature.repairability,
        feature.risk_score,
        float(feature.query_length),
        float(feature.call_depth),
        feature.dependency_density,
        feature.solver_domain_accuracy,
        feature.solver_overall_accuracy,
    ]
