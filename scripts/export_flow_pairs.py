#!/usr/bin/env python
from __future__ import annotations

import argparse
import json

from flowcurriculum_r0.blueprint import BlueprintEncoder
from flowcurriculum_r0.buffer import TaskBuffer
from flowcurriculum_r0.common.config import load_config, project_root
from flowcurriculum_r0.common.jsonl import append_jsonl
from flowcurriculum_r0.common.run_metadata import attach_run_metadata
from flowcurriculum_r0.flow import build_frontier_pool, build_source_pool, nearest_pairing
from flowcurriculum_r0.scorer import make_scorer_service
from flowcurriculum_r0.trainer import build_solver_state_summary


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="configs/flow_pair_smoke.json")
    args = parser.parse_args()

    root = project_root()
    config_path = root / args.config
    config = load_config(config_path)
    round_id = int(config["round_id"])
    buffer = TaskBuffer(root / config["buffer_dir"])
    tasks = buffer.load_tasks(round_id=round_id)
    executions = buffer.load_executions(round_id=round_id)
    blueprints = buffer.load_blueprints(round_id=round_id)
    if not blueprints:
        raise SystemExit("No blueprints found. Run scripts/run_baseline.py first.")

    state = build_solver_state_summary(round_id, tasks, executions)
    scorer = make_scorer_service(config, root)
    scored = scorer.score_many(blueprints, state)
    source_pool = build_source_pool(scored, float(config["source_quantile"]))
    frontier_pool = build_frontier_pool(scored, float(config["frontier_quantile"]))
    encoder = BlueprintEncoder(latent_dim=int(config["latent_dim"]))
    pairs = nearest_pairing(source_pool, frontier_pool, encoder, round_id=round_id)

    buffer.replace_latent_pairs(pairs)

    pairs_path = root / config["pairs_path"]
    pairs_path.parent.mkdir(parents=True, exist_ok=True)
    pairs_path.unlink(missing_ok=True)
    append_jsonl(pairs_path, [pair.to_dict() for pair in pairs])

    costs = [pair.cost for pair in pairs]
    summary = attach_run_metadata(
        {
            "round_id": round_id,
            "scorer_type": config.get("scorer_type", "heuristic"),
            "scorer_checkpoint": config.get("scorer_checkpoint", ""),
            "blueprints": len(blueprints),
            "source_pool": len(source_pool),
            "frontier_pool": len(frontier_pool),
            "pairs": len(pairs),
            "latent_dim": int(config["latent_dim"]),
            "mean_cost": sum(costs) / len(costs) if costs else 0.0,
            "max_cost": max(costs) if costs else 0.0,
            "pairs_path": str(pairs_path.relative_to(root)),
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


if __name__ == "__main__":
    main()
