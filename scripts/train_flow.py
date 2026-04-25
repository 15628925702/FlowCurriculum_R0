#!/usr/bin/env python
from __future__ import annotations

import argparse
import json

from flowcurriculum_r0.common.config import load_config, project_root
from flowcurriculum_r0.common.jsonl import read_jsonl
from flowcurriculum_r0.flow import LinearVelocityField, flow_mse
from flowcurriculum_r0.schemas import FlowTrainingRecord


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="configs/flow_train_smoke.json")
    args = parser.parse_args()

    root = project_root()
    config = load_config(root / args.config)
    records = [
        FlowTrainingRecord.from_dict(row)
        for row in read_jsonl(root / config["training_records_path"])
    ]
    if not records:
        raise SystemExit("No flow training records found. Run export_flow_training_data.py first.")

    model = LinearVelocityField.fit(
        records,
        epochs=int(config.get("epochs", 300)),
        learning_rate=float(config.get("learning_rate", 0.01)),
        l2=float(config.get("l2", 0.0001)),
    )
    predictions = model.predict_many(records)
    mse = flow_mse(records, predictions)

    checkpoint_path = root / config["checkpoint_path"]
    model.save(checkpoint_path)
    summary = {
        "records": len(records),
        "input_dim": model.input_dim,
        "output_dim": model.output_dim,
        "mse": mse,
        "checkpoint_path": str(checkpoint_path.relative_to(root)),
    }
    summary_path = root / config["summary_path"]
    summary_path.parent.mkdir(parents=True, exist_ok=True)
    summary_path.write_text(
        json.dumps(summary, ensure_ascii=False, indent=2, sort_keys=True),
        encoding="utf-8",
    )
    print(json.dumps(summary, ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()
