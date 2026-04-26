#!/usr/bin/env python
"""Train MLP difficulty scorer."""
from __future__ import annotations

import json
import sys
from pathlib import Path

from flowcurriculum_r0.buffer import TaskBuffer
from flowcurriculum_r0.scorer.mlp_model import MLPDifficultyScorer


def main() -> None:
    if len(sys.argv) < 2:
        print("Usage: train_mlp_scorer.py <config.json>")
        sys.exit(1)

    config_path = Path(sys.argv[1])
    with config_path.open() as f:
        config = json.load(f)

    buffer = TaskBuffer(config["buffer_path"])
    features = buffer.load_difficulty_features()
    labels = buffer.load_difficulty_labels()

    if not features or not labels:
        print("No features or labels found")
        sys.exit(1)

    feature_map = {f.task_id: f for f in features}
    label_map = {lb.task_id: lb for lb in labels}
    common_ids = set(feature_map.keys()) & set(label_map.keys())

    if not common_ids:
        print("No common task_ids between features and labels")
        sys.exit(1)

    train_features = [feature_map[tid] for tid in common_ids]
    train_labels = [label_map[tid].delayed_gain for tid in common_ids]

    hidden_dims = tuple(int(d) for d in config.get("hidden_dims", [64, 64]))
    epochs = int(config.get("epochs", 500))
    learning_rate = float(config.get("learning_rate", 0.001))
    l2 = float(config.get("l2", 0.0001))

    model = MLPDifficultyScorer.fit(
        features=train_features,
        labels=train_labels,
        hidden_dims=hidden_dims,
        epochs=epochs,
        learning_rate=learning_rate,
        l2=l2,
    )

    model.checkpoint_metadata = {
        "run_name": config.get("run_name", "mlp_scorer_training"),
        "training_config": config,
        "training_samples": len(train_features),
    }

    output_path = Path(config["output_path"])
    model.save(output_path)

    predictions = [model.predict(f) for f in train_features]
    mse = sum((p - l) ** 2 for p, l in zip(predictions, train_labels)) / len(train_labels)

    print(f"Trained MLP scorer on {len(train_features)} samples")
    print(f"Hidden dims: {hidden_dims}, Epochs: {epochs}")
    print(f"Train MSE: {mse:.5f}")
    print(f"Checkpoint saved to {output_path}")


if __name__ == "__main__":
    main()
