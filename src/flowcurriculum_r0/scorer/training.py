from __future__ import annotations

from pathlib import Path
from typing import Any

from flowcurriculum_r0.common.checkpointing import build_checkpoint_metadata
from flowcurriculum_r0.common.jsonl import read_jsonl
from flowcurriculum_r0.schemas import DifficultyFeatureRecord, DifficultyLabelRecord
from flowcurriculum_r0.scorer.eval import evaluate_predictions
from flowcurriculum_r0.scorer.linear_model import LinearDifficultyScorer
from flowcurriculum_r0.scorer.split import split_features_and_labels_by_round


def train_linear_scorer(config: dict[str, Any], root: Path) -> dict[str, Any]:
    features = [
        DifficultyFeatureRecord.from_dict(row)
        for row in read_jsonl(root / config["features_path"])
    ]
    labels = [
        DifficultyLabelRecord.from_dict(row)
        for row in read_jsonl(root / config["labels_path"])
    ]
    train_features, train_labels, eval_features, eval_labels = split_features_and_labels_by_round(
        features,
        labels,
        eval_round=config.get("eval_round"),
    )
    scorer = LinearDifficultyScorer.fit(
        train_features,
        train_labels,
        epochs=int(config.get("epochs", 200)),
        learning_rate=float(config.get("learning_rate", 0.05)),
        l2=float(config.get("l2", 0.001)),
    )
    train_metrics = evaluate_predictions(
        train_features,
        train_labels,
        scorer.predict_many(train_features),
    )
    eval_metrics = evaluate_predictions(
        eval_features,
        eval_labels,
        scorer.predict_many(eval_features),
    )

    checkpoint_path = root / config["checkpoint_path"]
    scorer.checkpoint_metadata = build_checkpoint_metadata(
        root=root,
        artifact_type="scorer_checkpoint",
        artifact_family="linear_difficulty_scorer",
        training_config=config,
        input_paths={
            "features_path": config["features_path"],
            "labels_path": config["labels_path"],
        },
        training_data_summary={
            "features": len(features),
            "labels": len(labels),
            "train_features": len(train_features),
            "train_labels": len(train_labels),
            "eval_features": len(eval_features),
            "eval_labels": len(eval_labels),
            "eval_round": config.get("eval_round"),
        },
    )
    scorer.save(checkpoint_path)
    return {
        "checkpoint_path": str(checkpoint_path.relative_to(root)),
        "checkpoint_metadata": scorer.checkpoint_metadata,
        "features": len(features),
        "labels": len(labels),
        "train_features": len(train_features),
        "train_labels": len(train_labels),
        "eval_features": len(eval_features),
        "eval_labels": len(eval_labels),
        "train_metrics": train_metrics,
        "eval_metrics": eval_metrics,
    }
