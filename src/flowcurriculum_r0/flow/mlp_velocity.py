from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np


@dataclass(frozen=True, slots=True)
class MLPVelocityField:
    input_dim: int
    output_dim: int
    hidden_dims: tuple[int, ...]
    weights: tuple[np.ndarray, ...]
    biases: tuple[np.ndarray, ...]

    def predict(self, z: list[float], u: float, h_t: dict[str, Any]) -> list[float]:
        x = np.array(z + [u], dtype=np.float64)
        if len(x) != self.input_dim:
            x = np.array(z, dtype=np.float64)
        for w, b in zip(self.weights[:-1], self.biases[:-1], strict=True):
            x = np.maximum(0, x @ w + b)
        x = x @ self.weights[-1] + self.biases[-1]
        return x.tolist()

    def save(self, path: Path, metadata: dict[str, Any] | None = None) -> None:
        data = {
            "model_type": "mlp_velocity_field",
            "input_dim": self.input_dim,
            "output_dim": self.output_dim,
            "hidden_dims": list(self.hidden_dims),
            "weights": [w.tolist() for w in self.weights],
            "biases": [b.tolist() for b in self.biases],
        }
        if metadata:
            data["checkpoint_metadata"] = metadata
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

    @classmethod
    def load(cls, path: Path) -> "MLPVelocityField":
        data = json.loads(path.read_text(encoding="utf-8"))
        return cls(
            input_dim=int(data["input_dim"]),
            output_dim=int(data["output_dim"]),
            hidden_dims=tuple(int(d) for d in data["hidden_dims"]),
            weights=tuple(np.array(w, dtype=np.float64) for w in data["weights"]),
            biases=tuple(np.array(b, dtype=np.float64) for b in data["biases"]),
        )


def train_mlp_flow(
    training_records: list[dict[str, Any]],
    input_dim: int,
    output_dim: int,
    hidden_dims: tuple[int, ...] = (64, 64),
    epochs: int = 1000,
    learning_rate: float = 0.001,
    l2: float = 0.01,
    eval_fraction: float = 0.2,
) -> tuple[MLPVelocityField, dict[str, Any]]:
    import random
    records = list(training_records)
    random.shuffle(records)
    split = int(len(records) * (1 - eval_fraction))
    train_records = records[:split]
    eval_records = records[split:]

    X_train = np.array([r["z_u"] for r in train_records], dtype=np.float64)
    y_train = np.array([r["target_velocity"] for r in train_records], dtype=np.float64)
    X_eval = np.array([r["z_u"] for r in eval_records], dtype=np.float64) if eval_records else None
    y_eval = np.array([r["target_velocity"] for r in eval_records], dtype=np.float64) if eval_records else None

    actual_input_dim = X_train.shape[1]
    actual_output_dim = y_train.shape[1]
    layers = [actual_input_dim] + list(hidden_dims) + [actual_output_dim]
    weights = [np.random.randn(layers[i], layers[i+1]) * 0.01 for i in range(len(layers)-1)]
    biases = [np.zeros(layers[i+1]) for i in range(len(layers)-1)]

    for epoch in range(epochs):
        activations = [X_train]
        for w, b in zip(weights[:-1], biases[:-1], strict=True):
            activations.append(np.maximum(0, activations[-1] @ w + b))
        y_pred = activations[-1] @ weights[-1] + biases[-1]

        loss = np.mean((y_pred - y_train) ** 2)
        for w in weights:
            loss += l2 * np.mean(w ** 2)

        grad = 2 * (y_pred - y_train) / len(y_train)
        weight_grads = []
        bias_grads = []

        for i in range(len(weights) - 1, -1, -1):
            weight_grads.insert(0, activations[i].T @ grad + 2 * l2 * weights[i])
            bias_grads.insert(0, np.sum(grad, axis=0))
            if i > 0:
                grad = (grad @ weights[i].T) * (activations[i] > 0)

        for i in range(len(weights)):
            weights[i] -= learning_rate * weight_grads[i]
            biases[i] -= learning_rate * bias_grads[i]

    field = MLPVelocityField(actual_input_dim, actual_output_dim, hidden_dims, tuple(weights), tuple(biases))

    def compute_metrics(X, y):
        y_pred = np.array([field.predict(x.tolist(), 0, {}) for x in X])
        mse = float(np.mean((y_pred - y) ** 2))
        return {"mse": mse, "count": float(len(X))}

    summary = {
        "train_metrics": compute_metrics(X_train, y_train),
        "eval_metrics": compute_metrics(X_eval, y_eval) if X_eval is not None else {},
        "all_metrics": compute_metrics(np.vstack([X_train, X_eval]) if X_eval is not None else X_train,
                                       np.vstack([y_train, y_eval]) if y_eval is not None else y_train),
        "input_dim": actual_input_dim,
        "output_dim": actual_output_dim,
        "hidden_dims": list(hidden_dims),
        "records": len(records),
        "train_records": len(train_records),
        "eval_records": len(eval_records),
    }
    return field, summary
