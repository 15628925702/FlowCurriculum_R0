#!/usr/bin/env python
from __future__ import annotations

import argparse
import json

from flowcurriculum_r0.common.config import load_config, project_root
from flowcurriculum_r0.common.jsonl import read_jsonl
from flowcurriculum_r0.common.run_metadata import attach_run_metadata
from flowcurriculum_r0.schemas import DifficultyFeatureRecord, DifficultyLabelRecord
from flowcurriculum_r0.scorer import (
    LinearDifficultyScorer,
    evaluate_predictions,
    split_features_and_labels_by_round,
)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="configs/scorer_smoke.json")
    args = parser.parse_args()

    root = project_root()
    config_path = root / args.config
    config = load_config(config_path)
    scorer = LinearDifficultyScorer.load(root / config["checkpoint_path"])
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
    all_metrics = evaluate_predictions(features, labels, scorer.predict_many(features))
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
    result = attach_run_metadata(
        {
            "checkpoint_path": config["checkpoint_path"],
            "features": len(features),
            "labels": len(labels),
            "train_features": len(train_features),
            "train_labels": len(train_labels),
            "eval_features": len(eval_features),
            "eval_labels": len(eval_labels),
            "all_metrics": all_metrics,
            "train_metrics": train_metrics,
            "eval_metrics": eval_metrics,
        },
        root,
        args.config,
        config,
    )
    eval_path = root / config["eval_path"]
    eval_path.parent.mkdir(parents=True, exist_ok=True)
    eval_path.write_text(
        json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True),
        encoding="utf-8",
    )
    print(json.dumps(result, ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()
