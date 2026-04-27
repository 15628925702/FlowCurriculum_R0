"""Train scorer with pairwise ranking loss."""
from __future__ import annotations

from pathlib import Path
from typing import Any

from flowcurriculum_r0.common.checkpointing import build_checkpoint_metadata
from flowcurriculum_r0.common.jsonl import read_jsonl
from flowcurriculum_r0.schemas import DifficultyFeatureRecord, DifficultyLabelRecord
from flowcurriculum_r0.scorer.eval import evaluate_predictions
from flowcurriculum_r0.scorer.linear_model import LinearDifficultyScorer
from flowcurriculum_r0.scorer.split import split_features_and_labels_by_round


def train_scorer_with_ranking_loss(config: dict[str, Any], root: Path) -> dict[str, Any]:
    """Train scorer with combined MSE + pairwise ranking loss."""
    features = [
        DifficultyFeatureRecord.from_dict(row)
        for row in read_jsonl(root / config["features_path"])
    ]
    labels = [
        DifficultyLabelRecord.from_dict(row)
        for row in read_jsonl(root / config["labels_path"])
    ]
    train_features, train_labels, eval_features, eval_labels = split_features_and_labels_by_round(
        features, labels, eval_round=config.get("eval_round")
    )

    scorer = _fit_with_ranking_loss(
        train_features,
        train_labels,
        epochs=int(config.get("epochs", 200)),
        learning_rate=float(config.get("learning_rate", 0.05)),
        l2=float(config.get("l2", 0.001)),
        ranking_weight=float(config.get("ranking_weight", 0.5)),
    )

    train_metrics = evaluate_predictions(
        train_features, train_labels, scorer.predict_many(train_features)
    )
    eval_metrics = evaluate_predictions(
        eval_features, eval_labels, scorer.predict_many(eval_features)
    )

    checkpoint_path = root / config["checkpoint_path"]
    scorer.checkpoint_metadata = build_checkpoint_metadata(
        root=root,
        artifact_type="scorer_checkpoint",
        artifact_family="linear_difficulty_scorer_ranking",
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
            "ranking_weight": config.get("ranking_weight", 0.5),
        },
    )
    scorer.save(checkpoint_path)
    return {
        "checkpoint_path": str(checkpoint_path.relative_to(root)),
        "features": len(features),
        "labels": len(labels),
        "train_metrics": train_metrics,
        "eval_metrics": eval_metrics,
    }


def _fit_with_ranking_loss(
    features: list[DifficultyFeatureRecord],
    labels: list[DifficultyLabelRecord],
    epochs: int,
    learning_rate: float,
    l2: float,
    ranking_weight: float,
) -> LinearDifficultyScorer:
    """Fit scorer with MSE + pairwise ranking loss."""
    from flowcurriculum_r0.scorer.vectorizer import FeatureVectorizer

    label_by_task = {label.task_id: label.delayed_gain for label in labels}
    train_features = [f for f in features if f.task_id in label_by_task]
    if not train_features:
        raise ValueError("No features match labels")

    vectorizer = FeatureVectorizer.fit(train_features)
    x_rows = vectorizer.transform_many(train_features)
    y_values = [label_by_task[f.task_id] for f in train_features]
    weights = [0.0 for _ in x_rows[0]]
    bias = sum(y_values) / len(y_values)

    pairs = _build_ranking_pairs(train_features, label_by_task)

    for _ in range(epochs):
        # MSE loss
        for idx, (x_row, y_value) in enumerate(zip(x_rows, y_values, strict=True)):
            pred = sum(w * x for w, x in zip(weights, x_row)) + bias
            error = pred - y_value
            for i in range(len(weights)):
                weights[i] -= learning_rate * (error * x_row[i] + l2 * weights[i])

        # Ranking loss
        for i_feat, j_feat, sign in pairs:
            x_i = vectorizer.transform(i_feat)
            x_j = vectorizer.transform(j_feat)
            pred_i = sum(w * x for w, x in zip(weights, x_i)) + bias
            pred_j = sum(w * x for w, x in zip(weights, x_j)) + bias
            margin_violation = max(0.0, -sign * (pred_i - pred_j) + 0.1)
            if margin_violation > 0:
                for k in range(len(weights)):
                    weights[k] -= learning_rate * ranking_weight * (-sign) * (x_i[k] - x_j[k])

    return LinearDifficultyScorer(vectorizer=vectorizer, weights=weights, bias=bias)


def _build_ranking_pairs(
    features: list[DifficultyFeatureRecord],
    label_by_task: dict[str, float],
) -> list[tuple[DifficultyFeatureRecord, DifficultyFeatureRecord, float]]:
    """Build pairwise ranking constraints."""
    pairs = []
    for i, feat_i in enumerate(features):
        if feat_i.task_id not in label_by_task:
            continue
        for feat_j in features[i + 1:]:
            if feat_j.task_id not in label_by_task:
                continue
            label_i = label_by_task[feat_i.task_id]
            label_j = label_by_task[feat_j.task_id]
            if abs(label_i - label_j) > 0.05:
                sign = 1.0 if label_i > label_j else -1.0
                pairs.append((feat_i, feat_j, sign))
    return pairs
