#!/usr/bin/env python
from __future__ import annotations

import argparse
import json
from pathlib import Path

from flowcurriculum_r0.baseline import run_baseline_round
from flowcurriculum_r0.blueprint import BlueprintEncoder, extract_blueprint
from flowcurriculum_r0.buffer import TaskBuffer
from flowcurriculum_r0.common.config import load_config, project_root
from flowcurriculum_r0.flow import build_frontier_pool, build_source_pool, sample_frontier_blueprints
from flowcurriculum_r0.metrics import coverage_entropy, frontier_alignment
from flowcurriculum_r0.scorer import make_scorer_service
from flowcurriculum_r0.trainer import build_solver_state_summary
from flowcurriculum_r0.verbalizer import blueprint_to_summary_prompt


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="configs/smoke.json")
    args = parser.parse_args()

    root = project_root()
    config = load_config(root / args.config)
    scorer = make_scorer_service(config, root)
    round_id = int(config["round_id"])
    buffer = TaskBuffer(root / config["buffer_dir"])
    if bool(config.get("reset_buffer", False)):
        buffer.clear()

    all_tasks = []
    all_executions = []
    all_blueprints = []
    rounds = int(config.get("rounds", 1))
    for offset in range(rounds):
        current_round = round_id + offset
        tasks, executions = run_baseline_round(current_round, int(config["task_count"]))
        blueprints = [extract_blueprint(task) for task in tasks]
        buffer.append_tasks(tasks)
        buffer.append_executions(executions)
        buffer.append_blueprints(blueprints)
        all_tasks.extend(tasks)
        all_executions.extend(executions)
        all_blueprints.extend(blueprints)

    state = build_solver_state_summary(round_id + rounds - 1, all_tasks, all_executions)
    blueprints = all_blueprints
    scored = scorer.score_many(blueprints, state)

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

    sample_scores = [scorer.score(sample, state) for sample in samples]
    result = {
        "round_id": round_id,
        "rounds": rounds,
        "tasks": len(all_tasks),
        "source_pool": len(source_pool),
        "frontier_pool": len(frontier_pool),
        "sampled_blueprints": len(samples),
        "latent_dim": len(latents[0]) if latents else 0,
        "frontier_alignment": frontier_alignment(
            sample_scores, threshold=float(config["frontier_threshold"])
        ),
        "coverage_entropy": coverage_entropy(samples),
        "example_prompt": prompts[0] if prompts else "",
        "buffer": buffer.summary(),
    }
    _write_run_output(root, config, "flow_curriculum_summary.json", result)
    print(json.dumps(result, ensure_ascii=False, sort_keys=True))


def _write_run_output(root: Path, config: dict, filename: str, payload: dict) -> None:
    run_name = str(config.get("run_name", "smoke"))
    target = root / "runs" / run_name / filename
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True), encoding="utf-8")


if __name__ == "__main__":
    main()
