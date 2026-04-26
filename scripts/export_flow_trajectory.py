#!/usr/bin/env python
from __future__ import annotations

import argparse
import json

from flowcurriculum_r0.common.config import load_config, project_root
from flowcurriculum_r0.common.jsonl import append_jsonl, read_jsonl
from flowcurriculum_r0.common.run_metadata import attach_run_metadata
from flowcurriculum_r0.flow import (
    LinearVelocityField,
    build_flow_trajectory_records,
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

    velocity_field = LinearVelocityField.load(root / config["checkpoint_path"])
    train_records, eval_records = split_flow_records_by_pair(
        records,
        eval_pair_fraction=float(config.get("eval_pair_fraction", 0.34)),
    )
    trajectory_records = []
    trajectory_records.extend(
        build_flow_trajectory_records(train_records, velocity_field, split="train")
    )
    trajectory_records.extend(
        build_flow_trajectory_records(eval_records, velocity_field, split="eval")
    )

    output_path = root / config["trajectory_path"]
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.unlink(missing_ok=True)
    append_jsonl(output_path, [record.to_dict() for record in trajectory_records])

    train_metrics = flow_diagnostics(train_records, velocity_field.predict_many(train_records))
    eval_metrics = flow_diagnostics(eval_records, velocity_field.predict_many(eval_records))
    all_metrics = flow_diagnostics(records, velocity_field.predict_many(records))
    summary = attach_run_metadata(
        {
            "records": len(records),
            "trajectory_records": len(trajectory_records),
            "train_records": len(train_records),
            "eval_records": len(eval_records),
            "trajectory_path": str(output_path.relative_to(root)),
            "train_metrics": train_metrics,
            "eval_metrics": eval_metrics,
            "all_metrics": all_metrics,
        },
        root,
        args.config,
        config,
    )
    summary_path = root / config["trajectory_summary_path"]
    summary_path.parent.mkdir(parents=True, exist_ok=True)
    summary_path.write_text(
        json.dumps(summary, ensure_ascii=False, indent=2, sort_keys=True),
        encoding="utf-8",
    )
    print(json.dumps(summary, ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()
