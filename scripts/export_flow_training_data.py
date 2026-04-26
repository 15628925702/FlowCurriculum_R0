#!/usr/bin/env python
from __future__ import annotations

import argparse
import json

from flowcurriculum_r0.buffer import TaskBuffer
from flowcurriculum_r0.common.config import load_config, project_root
from flowcurriculum_r0.common.jsonl import append_jsonl, read_jsonl
from flowcurriculum_r0.common.run_metadata import attach_run_metadata
from flowcurriculum_r0.flow import build_flow_training_records
from flowcurriculum_r0.schemas import LatentPairRecord


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="configs/flow_train_smoke.json")
    args = parser.parse_args()

    root = project_root()
    config_path = root / args.config
    config = load_config(config_path)
    pair_path = root / config["pairs_path"]
    pairs = [LatentPairRecord.from_dict(row) for row in read_jsonl(pair_path)]
    if not pairs:
        raise SystemExit("No latent pairs found. Run scripts/export_flow_pairs.py first.")

    records = build_flow_training_records(pairs, steps_per_pair=int(config["steps_per_pair"]))
    buffer = TaskBuffer(root / config["buffer_dir"])
    buffer.replace_flow_training_records(records)

    output_path = root / config["training_records_path"]
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.unlink(missing_ok=True)
    append_jsonl(output_path, [record.to_dict() for record in records])

    summary = attach_run_metadata(
        {
            "pairs": len(pairs),
            "records": len(records),
            "steps_per_pair": int(config["steps_per_pair"]),
            "training_records_path": str(output_path.relative_to(root)),
        },
        root,
        args.config,
        config,
    )
    print(json.dumps(summary, ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()
