#!/usr/bin/env python
from __future__ import annotations

import argparse
import json
from pathlib import Path

from flowcurriculum_r0.buffer import TaskBuffer
from flowcurriculum_r0.common.config import load_config, project_root
from flowcurriculum_r0.common.jsonl import append_jsonl
from flowcurriculum_r0.common.run_metadata import attach_run_metadata
from flowcurriculum_r0.scorer import build_delayed_gain_labels, build_difficulty_features
from flowcurriculum_r0.trainer import build_solver_state_summary


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="configs/smoke.json")
    args = parser.parse_args()

    root = project_root()
    config_path = root / args.config
    config = load_config(config_path)
    buffer = TaskBuffer(root / config["buffer_dir"])
    rounds = sorted({task.round_id for task in buffer.load_tasks()})
    if not rounds:
        raise SystemExit("No tasks found. Run scripts/run_baseline.py first.")

    all_features = []
    all_labels = []
    for round_id in rounds:
        tasks = buffer.load_tasks(round_id=round_id)
        executions = buffer.load_executions(round_id=round_id)
        blueprints = buffer.load_blueprints(round_id=round_id)
        state = build_solver_state_summary(round_id, tasks, executions)
        all_features.extend(build_difficulty_features(blueprints, executions, state))

        next_round = round_id + 1
        if next_round in rounds:
            all_labels.extend(
                build_delayed_gain_labels(
                    tasks,
                    executions,
                    buffer.load_tasks(round_id=next_round),
                    buffer.load_executions(round_id=next_round),
                )
            )

    buffer.replace_difficulty_features(all_features)
    buffer.replace_difficulty_labels(all_labels)

    output_dir = root / "runs" / str(config.get("run_name", "smoke"))
    output_dir.mkdir(parents=True, exist_ok=True)
    features_path = output_dir / "difficulty_features.jsonl"
    labels_path = output_dir / "difficulty_labels.jsonl"
    features_path.unlink(missing_ok=True)
    labels_path.unlink(missing_ok=True)
    append_jsonl(features_path, [feature.to_dict() for feature in all_features])
    append_jsonl(labels_path, [label.to_dict() for label in all_labels])

    result = attach_run_metadata(
        {
            "rounds": rounds,
            "features": len(all_features),
            "labels": len(all_labels),
            "features_path": str(features_path.relative_to(root)),
            "labels_path": str(labels_path.relative_to(root)),
        },
        root,
        args.config,
        config,
    )
    summary_path = output_dir / "scorer_data_summary.json"
    summary_path.write_text(
        json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True),
        encoding="utf-8",
    )
    print(json.dumps(result, ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()
