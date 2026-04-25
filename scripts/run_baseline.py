#!/usr/bin/env python
from __future__ import annotations

import argparse
import json

from flowcurriculum_r0.baseline import run_baseline_round
from flowcurriculum_r0.blueprint import extract_blueprint
from flowcurriculum_r0.buffer import TaskBuffer
from flowcurriculum_r0.common.config import load_config, project_root
from flowcurriculum_r0.trainer import build_solver_state_summary


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="configs/smoke.json")
    args = parser.parse_args()

    root = project_root()
    config = load_config(root / args.config)
    buffer = TaskBuffer(root / config["buffer_dir"])

    tasks, executions = run_baseline_round(
        round_id=int(config["round_id"]),
        task_count=int(config["task_count"]),
    )
    blueprints = [extract_blueprint(task) for task in tasks]
    state = build_solver_state_summary(int(config["round_id"]), tasks, executions)

    buffer.append_tasks(tasks)
    buffer.append_executions(executions)
    buffer.append_blueprints(blueprints)

    print(
        json.dumps(
            {
                "round_id": state.round_id,
                "tasks": len(tasks),
                "executions": len(executions),
                "blueprints": len(blueprints),
                "overall_accuracy": state.overall_accuracy,
            },
            ensure_ascii=False,
            sort_keys=True,
        )
    )


if __name__ == "__main__":
    main()
