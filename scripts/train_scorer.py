#!/usr/bin/env python
from __future__ import annotations

import argparse
import json

from flowcurriculum_r0.common.config import load_config, project_root
from flowcurriculum_r0.common.jsonl import read_jsonl
from flowcurriculum_r0.schemas import DifficultyFeatureRecord, DifficultyLabelRecord
from flowcurriculum_r0.scorer import LinearDifficultyScorer, evaluate_predictions


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="configs/scorer_smoke.json")
    args = parser.parse_args()

    root = project_root()
    config = load_config(root / args.config)
    features = [
        DifficultyFeatureRecord.from_dict(row)
        for row in read_jsonl(root / config["features_path"])
    ]
    labels = [
        DifficultyLabelRecord.from_dict(row)
        for row in read_jsonl(root / config["labels_path"])
    ]
    scorer = LinearDifficultyScorer.fit(
        features,
        labels,
        epochs=int(config.get("epochs", 200)),
        learning_rate=float(config.get("learning_rate", 0.05)),
        l2=float(config.get("l2", 0.001)),
    )
    predictions = scorer.predict_many(features)
    metrics = evaluate_predictions(features, labels, predictions)

    checkpoint_path = root / config["checkpoint_path"]
    scorer.save(checkpoint_path)
    result = {
        "checkpoint_path": str(checkpoint_path.relative_to(root)),
        "features": len(features),
        "labels": len(labels),
        "metrics": metrics,
    }
    print(json.dumps(result, ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()
