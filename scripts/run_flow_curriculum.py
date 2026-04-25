#!/usr/bin/env python
from __future__ import annotations

import argparse
import json

from flowcurriculum_r0.baseline import run_baseline_round
from flowcurriculum_r0.blueprint import BlueprintEncoder, extract_blueprint
from flowcurriculum_r0.buffer import TaskBuffer
from flowcurriculum_r0.common.config import load_config, project_root
from flowcurriculum_r0.flow import build_frontier_pool, build_source_pool, sample_frontier_blueprints
from flowcurriculum_r0.metrics import coverage_entropy, frontier_alignment
from flowcurriculum_r0.scorer import score_blueprint
from flowcurriculum_r0.trainer import build_solver_state_summary
from flowcurriculum_r0.verbalizer import blueprint_to_summary_prompt


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="configs/smoke.json")
    args = parser.parse_args()

    root = project_root()
    config = load_config(root / args.config)
    round_id = int(config["round_id"])
    buffer = TaskBuffer(root / config["buffer_dir"])

    tasks, executions = run_baseline_round(round_id, int(config["task_count"]))
    blueprints = [extract_blueprint(task) for task in tasks]
    state = build_solver_state_summary(round_id, tasks, executions)
    scored = [(blueprint, score_blueprint(blueprint, state)) for blueprint in blueprints]

    source_pool = build_source_pool(scored, float(config["source_quantile"]))
    frontier_pool = build_frontier_pool(scored, float(config["frontier_quantile"]))
    samples = sample_frontier_blueprints(
        frontier_pool,
        count=int(config["sample_count"]),
        round_id=round_id + 1,
    )
    prompts = [blueprint_to_summary_prompt(sample) for sample in samples]
    encoder = BlueprintEncoder(latent_dim=int(config["latent_dim"]))
    latents = encoder.encode_many(samples)

    buffer.append_tasks(tasks)
    buffer.append_executions(executions)
    buffer.append_blueprints(blueprints)

    sample_scores = [score_blueprint(sample, state) for sample in samples]
    result = {
        "round_id": round_id,
        "tasks": len(tasks),
        "source_pool": len(source_pool),
        "frontier_pool": len(frontier_pool),
        "sampled_blueprints": len(samples),
        "latent_dim": len(latents[0]) if latents else 0,
        "frontier_alignment": frontier_alignment(
            sample_scores, threshold=float(config["frontier_threshold"])
        ),
        "coverage_entropy": coverage_entropy(samples),
        "example_prompt": prompts[0] if prompts else "",
    }
    print(json.dumps(result, ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()
