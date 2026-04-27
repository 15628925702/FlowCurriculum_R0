#!/usr/bin/env python
"""Compare flow-guided curriculum with baseline strategies."""
from __future__ import annotations

import json
import sys
from pathlib import Path

from flowcurriculum_r0.baseline import BaselineGenerationConfig, run_baseline_round
from flowcurriculum_r0.baseline.loop import _solve_task
from flowcurriculum_r0.blueprint import extract_blueprint
from flowcurriculum_r0.buffer import TaskBuffer
from flowcurriculum_r0.flow import (
    build_source_pool,
    build_frontier_pool,
    sample_flow_guided_blueprints,
    sample_frontier_blueprints,
)
from flowcurriculum_r0.flow.linear_velocity import LinearVelocityField
from flowcurriculum_r0.scorer.service import HeuristicScorerService
from flowcurriculum_r0.schemas import SolverStateSummary, TaskRecord, TaskSpec, ToolSpec
from flowcurriculum_r0.verbalizer import create_task_prompt


def main() -> None:
    if len(sys.argv) < 2:
        print("Usage: compare_curriculum_strategies.py <config.json>")
        sys.exit(1)

    config_path = Path(sys.argv[1])
    with config_path.open() as f:
        config = json.load(f)

    baseline_config = BaselineGenerationConfig.from_dict(config.get("baseline_generation"))
    scorer_service = HeuristicScorerService()
    velocity_field = LinearVelocityField.load(config["flow_checkpoint"])

    strategies = ["baseline_only", "frontier_replay", "flow_guided"]
    results = {}

    for strategy in strategies:
        print(f"\nRunning strategy: {strategy}")
        buffer_path = Path(config["output_dir"]) / strategy / "buffer.jsonl"
        buffer = TaskBuffer(buffer_path)
        buffer.clear()

        rounds = int(config.get("rounds", 3))
        tasks_per_round = int(config.get("tasks_per_round", 10))
        sample_count = int(config.get("sample_count", 5))

        strategy_results = {"rounds": [], "total_success": 0, "total_tasks": 0}

        for round_id in range(1, rounds + 1):
            tasks, executions = run_baseline_round(round_id, tasks_per_round, baseline_config)
            buffer.append_tasks(tasks)
            buffer.append_executions(executions)
            blueprints = [extract_blueprint(task) for task in tasks]
            buffer.append_blueprints(blueprints)

            round_success = sum(1 for ex in executions if ex.success)
            strategy_results["total_success"] += round_success
            strategy_results["total_tasks"] += len(tasks)

            if round_id > 1 and strategy != "baseline_only":
                state = SolverStateSummary(round_id=round_id, overall_accuracy=0.7, bucket_accuracy={}, coverage_gaps={})
                source_blueprints = buffer.load_blueprints(round_id=round_id - 1)
                source_scored = scorer_service.score_many(source_blueprints, state)
                source_pool = build_source_pool(source_scored, quantile=0.4)

                frontier_blueprints = buffer.load_blueprints(round_id=round_id)
                frontier_scored = scorer_service.score_many(frontier_blueprints, state)
                frontier_pool = build_frontier_pool(frontier_scored, quantile=0.6)

                if source_pool and frontier_pool:
                    if strategy == "frontier_replay":
                        sampled_blueprints = sample_frontier_blueprints(
                            frontier_pool=frontier_pool,
                            round_id=round_id,
                            count=sample_count,
                        )
                    else:  # flow_guided
                        sampled_blueprints = sample_flow_guided_blueprints(
                            source_pool=source_pool,
                            frontier_pool=frontier_pool,
                            velocity_field=velocity_field,
                            round_id=round_id,
                            count=sample_count,
                            integration_steps=int(config.get("flow_integration_steps", 1)),
                            matching_strategy=config.get("matching_strategy", "greedy"),
                        )

                    curriculum_tasks = []
                    curriculum_executions = []
                    for blueprint in sampled_blueprints:
                        task_prompt = create_task_prompt(blueprint, round_id)
                        task = _prompt_to_task(task_prompt, baseline_config)
                        execution = _solve_task(task, baseline_config)
                        curriculum_tasks.append(task)
                        curriculum_executions.append(execution)

                    buffer.append_tasks(curriculum_tasks)
                    buffer.append_executions(curriculum_executions)
                    curriculum_blueprints = [extract_blueprint(task) for task in curriculum_tasks]
                    buffer.append_blueprints(curriculum_blueprints)

                    curriculum_success = sum(1 for ex in curriculum_executions if ex.success)
                    strategy_results["total_success"] += curriculum_success
                    strategy_results["total_tasks"] += len(curriculum_tasks)

            strategy_results["rounds"].append({
                "round_id": round_id,
                "cumulative_success_rate": strategy_results["total_success"] / strategy_results["total_tasks"],
            })

        results[strategy] = strategy_results

    comparison = {
        "strategies": results,
        "summary": {
            strategy: {
                "final_success_rate": results[strategy]["total_success"] / results[strategy]["total_tasks"],
                "total_tasks": results[strategy]["total_tasks"],
            }
            for strategy in strategies
        },
    }

    output_path = Path(config["output_dir"]) / "strategy_comparison.json"
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w") as f:
        json.dump(comparison, f, indent=2)

    print(f"\nStrategy comparison completed")
    for strategy in strategies:
        rate = comparison["summary"][strategy]["final_success_rate"]
        print(f"{strategy}: {rate:.3f}")
    print(f"Results written to {output_path}")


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
        spec=TaskSpec(domain=domain, context_type="verbalized", source="curriculum"),
    )


def _tool_spec(name: str) -> ToolSpec:
    parameters = {
        "search": {"query": "string"},
        "calculate": {"expr": "string"},
        "lookup": {"key": "string"},
    }
    descriptions = {
        "search": "Search for facts",
        "calculate": "Compute numeric results",
        "lookup": "Lookup structured records",
    }
    return ToolSpec(
        name=name,
        description=descriptions.get(name, f"Use the {name} tool"),
        parameters=parameters.get(name, {"input": "string"}),
    )


if __name__ == "__main__":
    main()
