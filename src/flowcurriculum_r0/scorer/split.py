from __future__ import annotations

from flowcurriculum_r0.schemas import DifficultyFeatureRecord, DifficultyLabelRecord


def split_features_and_labels_by_round(
    features: list[DifficultyFeatureRecord],
    labels: list[DifficultyLabelRecord],
    eval_round: int | None = None,
) -> tuple[
    list[DifficultyFeatureRecord],
    list[DifficultyLabelRecord],
    list[DifficultyFeatureRecord],
    list[DifficultyLabelRecord],
]:
    labeled_rounds = sorted({label.round_id for label in labels})
    if not labeled_rounds:
        return features, labels, [], []
    selected_eval_round = eval_round if eval_round is not None else labeled_rounds[-1]
    train_labels = [label for label in labels if label.round_id != selected_eval_round]
    eval_labels = [label for label in labels if label.round_id == selected_eval_round]
    train_task_ids = {label.task_id for label in train_labels}
    eval_task_ids = {label.task_id for label in eval_labels}
    train_features = [feature for feature in features if feature.task_id in train_task_ids]
    eval_features = [feature for feature in features if feature.task_id in eval_task_ids]
    if not train_features or not eval_features:
        return features, labels, [], []
    return train_features, train_labels, eval_features, eval_labels
