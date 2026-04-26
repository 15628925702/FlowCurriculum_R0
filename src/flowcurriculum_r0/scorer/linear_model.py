from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from flowcurriculum_r0.schemas import DifficultyFeatureRecord, DifficultyLabelRecord
from flowcurriculum_r0.scorer.vectorizer import FeatureVectorizer


@dataclass(slots=True)
class LinearDifficultyScorer:
    vectorizer: FeatureVectorizer
    weights: list[float]
    bias: float
    checkpoint_metadata: dict | None = None

    @classmethod
    def fit(
        cls,
        features: list[DifficultyFeatureRecord],
        labels: list[DifficultyLabelRecord],
        epochs: int = 200,
        learning_rate: float = 0.05,
        l2: float = 0.001,
    ) -> "LinearDifficultyScorer":
        label_by_task = {label.task_id: label for label in labels}
        train_features = [feature for feature in features if feature.task_id in label_by_task]
        if not train_features:
            raise ValueError("No feature records match labels")

        vectorizer = FeatureVectorizer.fit(train_features)
        x_rows = vectorizer.transform_many(train_features)
        y_values = [label_by_task[feature.task_id].delayed_gain for feature in train_features]
        weights = [0.0 for _ in x_rows[0]]
        bias = sum(y_values) / len(y_values)

        for _ in range(epochs):
            grad_w = [0.0 for _ in weights]
            grad_b = 0.0
            for x_row, y_value in zip(x_rows, y_values, strict=True):
                prediction = _dot(weights, x_row) + bias
                error = prediction - y_value
                for idx, value in enumerate(x_row):
                    grad_w[idx] += error * value
                grad_b += error
            scale = 1.0 / len(x_rows)
            for idx, weight in enumerate(weights):
                weights[idx] = weight - learning_rate * (grad_w[idx] * scale + l2 * weight)
            bias -= learning_rate * grad_b * scale

        return cls(vectorizer=vectorizer, weights=weights, bias=bias)

    def predict(self, feature: DifficultyFeatureRecord) -> float:
        return _dot(self.weights, self.vectorizer.transform(feature)) + self.bias

    def predict_many(self, features: list[DifficultyFeatureRecord]) -> list[float]:
        return [self.predict(feature) for feature in features]

    def to_dict(self) -> dict:
        return {
            "model_type": "linear_difficulty_scorer",
            "vectorizer": self.vectorizer.to_dict(),
            "feature_names": self.vectorizer.feature_names(),
            "weights": self.weights,
            "bias": self.bias,
            "checkpoint_metadata": self.checkpoint_metadata,
        }

    def save(self, path: str | Path) -> None:
        target = Path(path)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps(self.to_dict(), indent=2, sort_keys=True), encoding="utf-8")

    @classmethod
    def from_dict(cls, data: dict) -> "LinearDifficultyScorer":
        return cls(
            vectorizer=FeatureVectorizer.from_dict(data["vectorizer"]),
            weights=[float(item) for item in data["weights"]],
            bias=float(data["bias"]),
            checkpoint_metadata=data.get("checkpoint_metadata"),
        )

    @classmethod
    def load(cls, path: str | Path) -> "LinearDifficultyScorer":
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        if data.get("model_type") != "linear_difficulty_scorer":
            raise ValueError(f"Unsupported scorer checkpoint: {data.get('model_type')}")
        return cls.from_dict(data)


def _dot(weights: list[float], values: list[float]) -> float:
    return sum(weight * value for weight, value in zip(weights, values, strict=True))
