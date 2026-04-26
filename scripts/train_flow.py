#!/usr/bin/env python
from __future__ import annotations

import argparse
import json

from flowcurriculum_r0.common.config import load_config, project_root
from flowcurriculum_r0.common.jsonl import read_jsonl
from flowcurriculum_r0.common.run_metadata import attach_run_metadata
from flowcurriculum_r0.flow import (
    LinearVelocityField,
    flow_diagnostics,
    split_flow_records_by_pair,
)
from flowcurriculum_r0.schemas import FlowTrainingRecord


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="configs/flow_train_smoke.json")
    args = parser.parse_args()

    root = project_root()
    config_path = root / args.config
    config = load_config(config_path)
    records = [
        FlowTrainingRecord.from_dict(row)
        for row in read_jsonl(root / config["training_records_path"])
    ]
    if not records:
        raise SystemExit("No flow training records found. Run export_flow_training_data.py first.")

    train_records, eval_records = split_flow_records_by_pair(
        records,
        eval_pair_fraction=float(config.get("eval_pair_fraction", 0.34)),
    )

    model = LinearVelocityField.fit(
        train_records,
        epochs=int(config.get("epochs", 300)),
        learning_rate=float(config.get("learning_rate", 0.01)),
        l2=float(config.get("l2", 0.0001)),
    )
    train_metrics = flow_diagnostics(train_records, model.predict_many(train_records))
    eval_metrics = flow_diagnostics(eval_records, model.predict_many(eval_records))
    all_metrics = flow_diagnostics(records, model.predict_many(records))

    checkpoint_path = root / config["checkpoint_path"]
    model.save(checkpoint_path)
    summary = attach_run_metadata(
        {
            "records": len(records),
            "train_records": len(train_records),
            "eval_records": len(eval_records),
            "input_dim": model.input_dim,
            "output_dim": model.output_dim,
            "mse": all_metrics["mse"],
            "train_metrics": train_metrics,
            "eval_metrics": eval_metrics,
            "all_metrics": all_metrics,
            "checkpoint_path": str(checkpoint_path.relative_to(root)),
        },
        root,
        args.config,
        config,
    )
    summary_path = root / config["summary_path"]
    summary_path.parent.mkdir(parents=True, exist_ok=True)
    summary_path.write_text(
        json.dumps(summary, ensure_ascii=False, indent=2, sort_keys=True),
        encoding="utf-8",
    )
    print(json.dumps(summary, ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()
