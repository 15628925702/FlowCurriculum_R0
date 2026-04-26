#!/usr/bin/env python
"""Run complete verbalized curriculum loop with execution feedback."""
from __future__ import annotations

import json
import sys
from pathlib import Path

from flowcurriculum_r0.baseline import BaselineGenerationConfig, run_baseline_round
from flowcurriculum_r0.baseline.loop import _solve_task
from flowcurriculum_r0.blueprint import extract_blueprint
from flowcurriculum_r0.buffer import TaskBuffer
from flowcurriculum_r0.flow import build_source_pool, build_frontier_pool, sample_flow_guided_blueprints
from flowcurriculum_r0.flow.linear_velocity import LinearVelocityField
from flowcurriculum_r0.scorer.service import HeuristicScorerService
from flowcurriculum_r0.schemas import SolverStateSummary, TaskRecord, TaskSpec, ToolSpec
from flowcurriculum_r0.verbalizer import create_task_prompt


def main() -> None:
    if len(sys.argv) < 2:
        print("Usage: run_verbalized_loop.py <config.json>")
        sys.exit(1)

    config_path = Path(sys.argv[1])
    with config_path.open() as f:
        config = json.load(f)

    buffer_path = Path(config["buffer_path"])
    output_path = Path(config["output_path"])
    rounds = int(config.get("rounds", 3))
    tasks_per_round = int(config.get("tasks_per_round", 10))
    sample_count = int(config.get("sample_count", 5))

    baseline_config = BaselineGenerationConfig.from_dict(config.get("baseline_generation"))
    scorer_service = HeuristicScorerService()
    velocity_field = LinearVelocityField.load(config["flow_checkpoint"])

    buffer = TaskBuffer(buffer_path)
    summary = {"rounds": [], "verbalized_tasks": []}

    for round_id in range(1, rounds + 1):
        tasks, executions = run_baseline_round(round_id, tasks_per_round, baseline_config)
        buffer.append_tasks(tasks)
        buffer.append_executions(executions)
        blueprints = [extract_blueprint(task) for task in tasks]
        buffer.append_blueprints(blueprints)

        round_summary = {
            "round_id": round_id,
            "baseline_tasks": len(tasks),
            "baseline_success": sum(1 for ex in executions if ex.success),
        }

        if round_id > 1:
            state = SolverStateSummary(round_id=round_id, overall_accuracy=0.7, bucket_accuracy={}, coverage_gaps={})
            source_blueprints = buffer.load_blueprints(round_id=round_id - 1)
            source_scored = scorer_service.score_many(source_blueprints, state)
            source_pool = build_source_pool(source_scored, quantile=0.4)

            frontier_blueprints = buffer.load_blueprints(round_id=round_id)
            frontier_scored = scorer_service.score_many(frontier_blueprints, state)
            frontier_pool = build_frontier_pool(frontier_scored, quantile=0.6)

            if source_pool and frontier_pool:
                sampled_blueprints = sample_flow_guided_blueprints(
                    source_pool=source_pool,
                    frontier_pool=frontier_pool,
                    velocity_field=velocity_field,
                    round_id=round_id,
                    count=sample_count,
                    integration_steps=int(config.get("flow_integration_steps", 1)),
                    matching_strategy=config.get("matching_strategy", "greedy"),
                )

                verbalized_tasks = []
                verbalized_executions = []
                for blueprint in sampled_blueprints:
                    task_prompt = create_task_prompt(blueprint, round_id)
                    task = _prompt_to_task(task_prompt, baseline_config)
                    execution = _solve_task(task, baseline_config)
                    verbalized_tasks.append(task)
                    verbalized_executions.append(execution)
                    summary["verbalized_tasks"].append({
                        "task_id": task.task_id,
                        "round_id": round_id,
                        "prompt": task_prompt.prompt,
                        "success": execution.success,
                    })

                buffer.append_tasks(verbalized_tasks)
                buffer.append_executions(verbalized_executions)
                verbalized_blueprints = [extract_blueprint(task) for task in verbalized_tasks]
                buffer.append_blueprints(verbalized_blueprints)

                round_summary["verbalized_tasks"] = len(verbalized_tasks)
                round_summary["verbalized_success"] = sum(1 for ex in verbalized_executions if ex.success)

        summary["rounds"].append(round_summary)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w") as f:
        json.dump(summary, f, indent=2)

    print(f"Verbalized loop completed: {len(summary['verbalized_tasks'])} verbalized tasks executed")
    print(f"Summary written to {output_path}")


def _prompt_to_task(task_prompt, baseline_config: BaselineGenerationConfig) -> TaskRecord:
    metadata = task_prompt.metadata
    domain = metadata["domain"]
    menu_size = min(metadata["menu_size"], len(baseline_config.tool_names))
    tool_names = list(baseline_config.tool_names[:menu_size])
    menu = [_tool_spec(name) for name in tool_names]

    return TaskRecord(
        task_id=task_prompt.blueprint.task_id,
        round_id=task_prompt.metadata["round_id"],
        query=task_prompt.prompt,
        tool_menu=menu,
        gold_calls=[],
        spec=TaskSpec(domain=domain, context_type="verbalized", source="flow_guided"),
    )


def _tool_spec(name: str) -> ToolSpec:
    parameters = {
        "search": {"query": "string"},
        "calculate": {"expr": "string"},
        "lookup": {"key": "string"},
        "filter": {"field": "string", "value": "string"},
        "rank": {"key": "string", "limit": "integer"},
        "summarize": {"document": "string"},
    }
    descriptions = {
        "search": "Search for facts",
        "calculate": "Compute numeric results",
        "lookup": "Lookup structured records",
        "filter": "Filter records by a field",
        "rank": "Rank candidate records",
        "summarize": "Summarize a retrieved record",
    }
    return ToolSpec(
        name=name,
        description=descriptions.get(name, f"Use the {name} tool"),
        parameters=parameters.get(name, {"input": "string"}),
    )


if __name__ == "__main__":
    main()
