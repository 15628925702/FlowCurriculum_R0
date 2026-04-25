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
    scorer = LinearDifficultyScorer.load(root / config["checkpoint_path"])
    features = [
        DifficultyFeatureRecord.from_dict(row)
        for row in read_jsonl(root / config["features_path"])
    ]
    labels = [
        DifficultyLabelRecord.from_dict(row)
        for row in read_jsonl(root / config["labels_path"])
    ]
    metrics = evaluate_predictions(features, labels, scorer.predict_many(features))
    result = {
        "checkpoint_path": config["checkpoint_path"],
        "features": len(features),
        "labels": len(labels),
        "metrics": metrics,
    }
    eval_path = root / config["eval_path"]
    eval_path.parent.mkdir(parents=True, exist_ok=True)
    eval_path.write_text(
        json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True),
        encoding="utf-8",
    )
    print(json.dumps(result, ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()
