#!/usr/bin/env python
"""Run flow curriculum with verbalized prompts."""
from __future__ import annotations

import json
import sys
from pathlib import Path

from flowcurriculum_r0.baseline import BaselineGenerationConfig, run_baseline_round
from flowcurriculum_r0.blueprint import extract_blueprint
from flowcurriculum_r0.buffer import TaskBuffer
from flowcurriculum_r0.flow import build_source_pool, build_frontier_pool, sample_flow_guided_blueprints
from flowcurriculum_r0.flow.linear_velocity import LinearVelocityField
from flowcurriculum_r0.scorer.service import HeuristicScorerService
from flowcurriculum_r0.schemas import SolverStateSummary
from flowcurriculum_r0.verbalizer import create_task_prompt


def main() -> None:
    if len(sys.argv) < 2:
        print("Usage: run_verbalized_curriculum.py <config.json>")
        sys.exit(1)

    config_path = Path(sys.argv[1])
    with config_path.open() as f:
        config = json.load(f)

    buffer_path = Path(config["buffer_path"])
    output_path = Path(config["output_path"])
    rounds = int(config.get("rounds", 3))
    tasks_per_round = int(config.get("tasks_per_round", 10))
    sample_count = int(config.get("sample_count", 5))

    baseline_config = BaselineGenerationConfig.from_dict(
        config.get("baseline_generation")
    )
    scorer_service = HeuristicScorerService()

    flow_checkpoint_path = config.get("flow_checkpoint")
    if not flow_checkpoint_path:
        print("Error: flow_checkpoint required")
        sys.exit(1)

    with Path(flow_checkpoint_path).open() as f:
        checkpoint_data = json.load(f)
    velocity_field = LinearVelocityField.load(flow_checkpoint_path)

    buffer = TaskBuffer(buffer_path)

    for round_id in range(1, rounds + 1):
        tasks, executions = run_baseline_round(
            round_id, tasks_per_round, baseline_config
        )
        buffer.append_tasks(tasks)
        buffer.append_executions(executions)
        blueprints = [extract_blueprint(task) for task in tasks]
        buffer.append_blueprints(blueprints)

        if round_id == 1:
            continue

        state = SolverStateSummary(
            round_id=round_id,
            overall_accuracy=0.7,
            bucket_accuracy={},
            coverage_gaps={},
        )

        source_blueprints = buffer.load_blueprints(round_id=round_id - 1)
        source_scored = scorer_service.score_many(source_blueprints, state)
        source_pool = build_source_pool(source_scored, quantile=0.4)

        frontier_blueprints = buffer.load_blueprints(round_id=round_id)
        frontier_scored = scorer_service.score_many(frontier_blueprints, state)
        frontier_pool = build_frontier_pool(frontier_scored, quantile=0.6)

        if not source_pool or not frontier_pool:
            continue

        sampled_blueprints = sample_flow_guided_blueprints(
            source_pool=source_pool,
            frontier_pool=frontier_pool,
            velocity_field=velocity_field,
            round_id=round_id,
            count=sample_count,
            integration_steps=int(config.get("flow_integration_steps", 1)),
            matching_strategy=config.get("matching_strategy", "greedy"),
        )

        prompts = [
            create_task_prompt(blueprint, round_id) for blueprint in sampled_blueprints
        ]

        output_path.parent.mkdir(parents=True, exist_ok=True)
        with output_path.open("w") as f:
            for prompt in prompts:
                f.write(
                    json.dumps(
                        {
                            "round_id": round_id,
                            "task_id": prompt.blueprint.task_id,
                            "prompt": prompt.prompt,
                            "metadata": prompt.metadata,
                        }
                    )
                    + "\n"
                )

    print(f"Verbalized prompts written to {output_path}")


if __name__ == "__main__":
    main()
