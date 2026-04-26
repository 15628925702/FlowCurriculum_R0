from __future__ import annotations

from pathlib import Path
from typing import Any

from flowcurriculum_r0.baseline import run_baseline_round
from flowcurriculum_r0.buffer import TaskBuffer
from flowcurriculum_r0.blueprint import extract_blueprint
from flowcurriculum_r0.flow.linear_velocity import LinearVelocityField
from flowcurriculum_r0.flow.pool_builder import build_frontier_pool, build_source_pool
from flowcurriculum_r0.flow.sampler import (
    sample_flow_guided_blueprints,
    sample_frontier_blueprints,
    trajectory_diagnostics,
)
from flowcurriculum_r0.metrics import (
    count_distribution,
    coverage_entropy,
    frontier_alignment,
    sampler_comparison_explanation,
)
from flowcurriculum_r0.scorer import make_scorer_service

from flowcurriculum_r0.trainer import build_solver_state_summary


def run_sampler_comparison(config: dict[str, Any], root: Path) -> dict[str, Any]:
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
        tasks, executions = run_baseline_round(
            current_round,
            int(config["task_count"]),
            generation_config=config.get("baseline_generation"),
        )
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
        diversify_by=config.get("frontier_replay_diversify_by"),
    )
    flow_samples = sample_flow_guided_blueprints(
        source_pool,
        frontier_pool,
        velocity_field=velocity_field,
        count=int(config["sample_count"]),
        round_id=round_id + 1,
        step_size=float(config.get("flow_step_size", 0.5)),
        integration_steps=int(config.get("flow_integration_steps", 1)),
        diversify_by=config.get("flow_guided_diversify_by"),
        matching_strategy=config.get("matching_strategy", "greedy"),
        diversity_weight=float(config.get("diversity_weight", 1.0)),
    )
    frontier_summary = sampler_summary(
        frontier_samples,
        source_pool,
        scorer,
        state,
        frontier_threshold=float(config["frontier_threshold"]),
    )
    flow_summary = sampler_summary(
        flow_samples,
        source_pool,
        scorer,
        state,
        frontier_threshold=float(config["frontier_threshold"]),
    )

    return {
        "round_id": round_id,
        "rounds": int(config.get("rounds", 1)),
        "tasks": len(all_tasks),
        "scorer_type": config.get("scorer_type", "heuristic"),
        "source_pool": len(source_pool),
        "frontier_pool": len(frontier_pool),
        "sample_count": int(config["sample_count"]),
        "flow_step_size": float(config.get("flow_step_size", 0.5)),
        "flow_integration_steps": int(config.get("flow_integration_steps", 1)),
        "pool_diversity": pool_diversity(source_pool, frontier_pool),
        "samplers": {
            "frontier_replay": frontier_summary,
            "flow_guided": flow_summary,
        },
        "comparison_explanation": sampler_comparison_explanation(
            frontier_summary,
            flow_summary,
        ),
        "buffer": buffer.summary(),
    }


def sampler_summary(
    samples,
    source_pool,
    scorer,
    state,
    frontier_threshold: float,
) -> dict[str, Any]:
    sample_scores = [scorer.score(sample, state) for sample in samples]
    return {
        "sampled_blueprints": len(samples),
        "sample_task_ids": [sample.task_id for sample in samples],
        "sample_domains": [sample.domain for sample in samples],
        "sample_call_depths": [sample.call_depth for sample in samples],
        "sample_menu_sizes": [sample.menu_size for sample in samples],
        "domain_distribution": count_distribution(sample.domain for sample in samples),
        "call_depth_distribution": count_distribution(str(sample.call_depth) for sample in samples),
        "menu_size_distribution": count_distribution(str(sample.menu_size) for sample in samples),
        "frontier_alignment": frontier_alignment(sample_scores, threshold=frontier_threshold),
        "coverage_entropy": coverage_entropy(samples),
        "trajectory": trajectory_diagnostics(source_pool, samples),
    }


def pool_diversity(source_pool, frontier_pool) -> dict[str, Any]:
    source_blueprints = [blueprint for blueprint, _ in source_pool]
    frontier_blueprints = [blueprint for blueprint, _ in frontier_pool]
    return {
        "source_domains": sorted({blueprint.domain for blueprint in source_blueprints}),
        "frontier_domains": sorted({blueprint.domain for blueprint in frontier_blueprints}),
        "source_call_depths": sorted({blueprint.call_depth for blueprint in source_blueprints}),
        "frontier_call_depths": sorted({blueprint.call_depth for blueprint in frontier_blueprints}),
        "source_menu_sizes": sorted({blueprint.menu_size for blueprint in source_blueprints}),
        "frontier_menu_sizes": sorted({blueprint.menu_size for blueprint in frontier_blueprints}),
        "source_coverage_entropy": coverage_entropy(source_blueprints),
        "frontier_coverage_entropy": coverage_entropy(frontier_blueprints),
    }
