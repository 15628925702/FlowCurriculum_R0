#!/usr/bin/env python
from __future__ import annotations

import argparse
import json

from flowcurriculum_r0.baseline import run_baseline_round
from flowcurriculum_r0.blueprint import extract_blueprint
from flowcurriculum_r0.buffer import TaskBuffer
from flowcurriculum_r0.common.config import load_config, project_root
from flowcurriculum_r0.common.run_metadata import attach_run_metadata
from flowcurriculum_r0.flow import (
    export_flow_pairs,
    export_flow_training_records,
    train_linear_flow,
)
from flowcurriculum_r0.scorer import export_scorer_data, train_linear_scorer


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="configs/diverse_training_pipeline.json")
    args = parser.parse_args()

    root = project_root()
    config_path = root / args.config
    config = load_config(config_path)
    summary = attach_run_metadata(
        run_diverse_training_pipeline(config, root),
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


def run_diverse_training_pipeline(config: dict, root) -> dict:
    baseline_config = config["baseline"]
    scorer_config = config["scorer"]
    flow_pair_config = config["flow_pairs"]
    flow_train_config = config["flow_train"]

    buffer = TaskBuffer(root / baseline_config["buffer_dir"])
    if bool(baseline_config.get("reset_buffer", False)):
        buffer.clear()

    start_round = int(baseline_config["round_id"])
    rounds = int(baseline_config.get("rounds", 1))
    all_tasks = []
    all_executions = []
    all_blueprints = []
    for offset in range(rounds):
        round_id = start_round + offset
        tasks, executions = run_baseline_round(
            round_id,
            int(baseline_config["task_count"]),
            generation_config=baseline_config.get("baseline_generation"),
        )
        blueprints = [extract_blueprint(task) for task in tasks]
        buffer.append_tasks(tasks)
        buffer.append_executions(executions)
        buffer.append_blueprints(blueprints)
        all_tasks.extend(tasks)
        all_executions.extend(executions)
        all_blueprints.extend(blueprints)

    scorer_data = export_scorer_data(scorer_config, root)
    scorer_train = train_linear_scorer(scorer_config, root)
    flow_pairs = export_flow_pairs(flow_pair_config, root)
    flow_training_data = export_flow_training_records(flow_train_config, root)
    flow_train = train_linear_flow(flow_train_config, root)

    return {
        "baseline": {
            "rounds": rounds,
            "tasks": len(all_tasks),
            "executions": len(all_executions),
            "blueprints": len(all_blueprints),
            "buffer_dir": baseline_config["buffer_dir"],
        },
        "scorer_data": scorer_data,
        "scorer_train": scorer_train,
        "flow_pairs": flow_pairs,
        "flow_training_data": flow_training_data,
        "flow_train": flow_train,
    }


if __name__ == "__main__":
    main()
