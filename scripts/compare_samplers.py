#!/usr/bin/env python
from __future__ import annotations

import argparse
import json

from flowcurriculum_r0.baseline import run_baseline_round
from flowcurriculum_r0.buffer import TaskBuffer
from flowcurriculum_r0.blueprint import extract_blueprint
from flowcurriculum_r0.common.config import load_config, project_root
from flowcurriculum_r0.common.run_metadata import attach_run_metadata
from flowcurriculum_r0.flow import (
    LinearVelocityField,
    build_frontier_pool,
    build_source_pool,
    sample_flow_guided_blueprints,
    sample_frontier_blueprints,
    trajectory_diagnostics,
)
from flowcurriculum_r0.metrics import coverage_entropy, frontier_alignment
from flowcurriculum_r0.scorer import make_scorer_service
from flowcurriculum_r0.trainer import build_solver_state_summary


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="configs/sampler_compare_smoke.json")
    args = parser.parse_args()

    root = project_root()
    config_path = root / args.config
    config = load_config(config_path)
    scorer = make_scorer_service(config, root)
    round_id = int(config["round_id"])
    buffer = TaskBuffer(root / config["buffer_dir"])
    if bool(config.get("reset_buffer", False)):
        buffer.clear()

    all_tasks = []
    all_executions = []
    all_blueprints = []
    for offset in range(int(config.get("rounds", 1))):
        current_round = round_id + offset
        tasks, executions = run_baseline_round(current_round, int(config["task_count"]))
        blueprints = [extract_blueprint(task) for task in tasks]
        buffer.append_tasks(tasks)
        buffer.append_executions(executions)
        buffer.append_blueprints(blueprints)
        all_tasks.extend(tasks)
        all_executions.extend(executions)
        all_blueprints.extend(blueprints)

    state = build_solver_state_summary(
        round_id + int(config.get("rounds", 1)) - 1,
        all_tasks,
        all_executions,
    )
    scored = scorer.score_many(all_blueprints, state)
    source_pool = build_source_pool(scored, float(config["source_quantile"]))
    frontier_pool = build_frontier_pool(scored, float(config["frontier_quantile"]))
    velocity_field = LinearVelocityField.load(root / config["flow_checkpoint"])

    frontier_samples = sample_frontier_blueprints(
        frontier_pool,
        count=int(config["sample_count"]),
        round_id=round_id + 1,
    )
    flow_samples = sample_flow_guided_blueprints(
        source_pool,
        frontier_pool,
        velocity_field=velocity_field,
        count=int(config["sample_count"]),
        round_id=round_id + 1,
        step_size=float(config.get("flow_step_size", 0.5)),
        integration_steps=int(config.get("flow_integration_steps", 1)),
    )

    summary = attach_run_metadata(
        {
            "round_id": round_id,
            "rounds": int(config.get("rounds", 1)),
            "tasks": len(all_tasks),
            "scorer_type": config.get("scorer_type", "heuristic"),
            "source_pool": len(source_pool),
            "frontier_pool": len(frontier_pool),
            "sample_count": int(config["sample_count"]),
            "flow_step_size": float(config.get("flow_step_size", 0.5)),
            "flow_integration_steps": int(config.get("flow_integration_steps", 1)),
            "samplers": {
                "frontier_replay": _sampler_summary(
                    frontier_samples,
                    source_pool,
                    scorer,
                    state,
                    frontier_threshold=float(config["frontier_threshold"]),
                ),
                "flow_guided": _sampler_summary(
                    flow_samples,
                    source_pool,
                    scorer,
                    state,
                    frontier_threshold=float(config["frontier_threshold"]),
                ),
            },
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


def _sampler_summary(
    samples,
    source_pool,
    scorer,
    state,
    frontier_threshold: float,
) -> dict:
    sample_scores = [scorer.score(sample, state) for sample in samples]
    return {
        "sampled_blueprints": len(samples),
        "sample_task_ids": [sample.task_id for sample in samples],
        "sample_domains": [sample.domain for sample in samples],
        "frontier_alignment": frontier_alignment(sample_scores, threshold=frontier_threshold),
        "coverage_entropy": coverage_entropy(samples),
        "trajectory": trajectory_diagnostics(source_pool, samples),
    }


if __name__ == "__main__":
    main()
