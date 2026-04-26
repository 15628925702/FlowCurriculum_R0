from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from flowcurriculum_r0.schemas import FlowTrainingRecord


@dataclass(slots=True)
class LinearVelocityField:
    weights: list[list[float]]
    bias: list[float]
    input_dim: int
    output_dim: int
    checkpoint_metadata: dict | None = None

    @classmethod
    def fit(
        cls,
        records: list[FlowTrainingRecord],
        epochs: int = 300,
        learning_rate: float = 0.01,
        l2: float = 0.0001,
    ) -> "LinearVelocityField":
        if not records:
            raise ValueError("No flow training records provided")
        x_rows = [_features(record) for record in records]
        y_rows = [record.target_velocity for record in records]
        input_dim = len(x_rows[0])
        output_dim = len(y_rows[0])
        weights = [[0.0 for _ in range(input_dim)] for _ in range(output_dim)]
        bias = [sum(row[j] for row in y_rows) / len(y_rows) for j in range(output_dim)]

        for _ in range(epochs):
            grad_w = [[0.0 for _ in range(input_dim)] for _ in range(output_dim)]
            grad_b = [0.0 for _ in range(output_dim)]
            for x_row, y_row in zip(x_rows, y_rows, strict=True):
                pred = _predict_raw(weights, bias, x_row)
                for out_idx in range(output_dim):
                    error = pred[out_idx] - y_row[out_idx]
                    grad_b[out_idx] += error
                    for in_idx, value in enumerate(x_row):
                        grad_w[out_idx][in_idx] += error * value
            scale = 1.0 / len(x_rows)
            for out_idx in range(output_dim):
                for in_idx in range(input_dim):
                    weight = weights[out_idx][in_idx]
                    weights[out_idx][in_idx] = weight - learning_rate * (
                        grad_w[out_idx][in_idx] * scale + l2 * weight
                    )
                bias[out_idx] -= learning_rate * grad_b[out_idx] * scale
        return cls(weights=weights, bias=bias, input_dim=input_dim, output_dim=output_dim)

    def predict(self, record: FlowTrainingRecord) -> list[float]:
        return _predict_raw(self.weights, self.bias, _features(record))

    def predict_many(self, records: list[FlowTrainingRecord]) -> list[list[float]]:
        return [self.predict(record) for record in records]

    def save(self, path: str | Path) -> None:
        target = Path(path)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(
            json.dumps(self.to_dict(), indent=2, sort_keys=True),
            encoding="utf-8",
        )

    def to_dict(self) -> dict:
        return {
            "model_type": "linear_velocity_field",
            "weights": self.weights,
            "bias": self.bias,
            "input_dim": self.input_dim,
            "output_dim": self.output_dim,
            "checkpoint_metadata": self.checkpoint_metadata,
        }

    @classmethod
    def load(cls, path: str | Path) -> "LinearVelocityField":
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        if data.get("model_type") != "linear_velocity_field":
            raise ValueError(f"Unsupported flow checkpoint: {data.get('model_type')}")
        return cls(
            weights=[[float(v) for v in row] for row in data["weights"]],
            bias=[float(v) for v in data["bias"]],
            input_dim=int(data["input_dim"]),
            output_dim=int(data["output_dim"]),
            checkpoint_metadata=data.get("checkpoint_metadata"),
        )


def flow_mse(records: list[FlowTrainingRecord], predictions: list[list[float]]) -> float:
    if not records:
        return 0.0
    total = 0.0
    count = 0
    for record, prediction in zip(records, predictions, strict=True):
        for pred, target in zip(prediction, record.target_velocity, strict=True):
            total += (pred - target) ** 2
            count += 1
    return total / count if count else 0.0


def _features(record: FlowTrainingRecord) -> list[float]:
    return list(record.z_u) + [record.u]


def _predict_raw(weights: list[list[float]], bias: list[float], x_row: list[float]) -> list[float]:
    return [
        sum(weight * value for weight, value in zip(row, x_row, strict=True)) + bias_value
        for row, bias_value in zip(weights, bias, strict=True)
    ]
