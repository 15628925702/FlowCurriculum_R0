#!/usr/bin/env python
from __future__ import annotations

import argparse
import json
from pathlib import Path

from flowcurriculum_r0.baseline import run_baseline_round
from flowcurriculum_r0.blueprint import extract_blueprint
from flowcurriculum_r0.buffer import TaskBuffer
from flowcurriculum_r0.common.config import load_config, project_root
from flowcurriculum_r0.common.run_metadata import attach_run_metadata
from flowcurriculum_r0.trainer import build_solver_state_summary


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="configs/smoke.json")
    args = parser.parse_args()

    root = project_root()
    config_path = root / args.config
    config = load_config(config_path)
    buffer = TaskBuffer(root / config["buffer_dir"])
    if bool(config.get("reset_buffer", False)):
        buffer.clear()

    rounds = int(config.get("rounds", 1))
    start_round = int(config["round_id"])
    state_payloads = []
    for offset in range(rounds):
        round_id = start_round + offset
        tasks, executions = run_baseline_round(
            round_id=round_id,
            task_count=int(config["task_count"]),
            generation_config=config.get("baseline_generation"),
        )
        blueprints = [extract_blueprint(task) for task in tasks]
        state = build_solver_state_summary(round_id, tasks, executions)

        buffer.append_tasks(tasks)
        buffer.append_executions(executions)
        buffer.append_blueprints(blueprints)
        state_payloads.append(state.to_dict())

    result = attach_run_metadata(
        {"states": state_payloads, "buffer": buffer.summary()},
        root,
        args.config,
        config,
    )
    _write_run_output(root, config, "baseline_summary.json", result)
    print(json.dumps(result, ensure_ascii=False, sort_keys=True))


def _write_run_output(root: Path, config: dict, filename: str, payload: dict) -> None:
    run_name = str(config.get("run_name", "smoke"))
    target = root / "runs" / run_name / filename
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True), encoding="utf-8")


if __name__ == "__main__":
    main()
