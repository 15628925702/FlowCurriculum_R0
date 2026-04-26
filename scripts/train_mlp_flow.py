#!/usr/bin/env python
from __future__ import annotations

import argparse
import json

from flowcurriculum_r0.common.config import load_config, project_root
from flowcurriculum_r0.common.run_metadata import attach_run_metadata
from flowcurriculum_r0.flow import train_mlp_flow


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="configs/mlp_flow_smoke.json")
    args = parser.parse_args()

    root = project_root()
    config_path = root / args.config
    config = load_config(config_path)

    training_records_path = root / config["training_records_path"]
    training_records = [
        json.loads(line)
        for line in training_records_path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]

    field, summary = train_mlp_flow(
        training_records,
        input_dim=int(config["input_dim"]),
        output_dim=int(config["output_dim"]),
        hidden_dims=tuple(int(d) for d in config.get("hidden_dims", [64, 64])),
        epochs=int(config.get("epochs", 1000)),
        learning_rate=float(config.get("learning_rate", 0.001)),
        l2=float(config.get("l2", 0.01)),
        eval_fraction=float(config.get("eval_fraction", 0.2)),
    )

    checkpoint_path = root / config["checkpoint_path"]
    field.save(checkpoint_path)

    summary = attach_run_metadata(summary, root, args.config, config)
    summary_path = root / config["summary_path"]
    summary_path.parent.mkdir(parents=True, exist_ok=True)
    summary_path.write_text(
        json.dumps(summary, ensure_ascii=False, indent=2, sort_keys=True),
        encoding="utf-8",
    )
    print(json.dumps(summary, ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()
