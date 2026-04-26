from __future__ import annotations

from pathlib import Path
from typing import Any

from flowcurriculum_r0.blueprint import BlueprintEncoder
from flowcurriculum_r0.buffer import TaskBuffer
from flowcurriculum_r0.common.jsonl import append_jsonl, read_jsonl
from flowcurriculum_r0.flow.pairing import diversity_aware_pairing, nearest_pairing, ot_pairing
from flowcurriculum_r0.flow.pool_builder import build_frontier_pool, build_source_pool
from flowcurriculum_r0.flow.training_data import build_flow_training_records
from flowcurriculum_r0.schemas import LatentPairRecord
from flowcurriculum_r0.scorer import make_scorer_service
from flowcurriculum_r0.trainer import build_solver_state_summary


def export_flow_pairs(config: dict[str, Any], root: Path) -> dict[str, Any]:
    round_id = int(config["round_id"])
    buffer = TaskBuffer(root / config["buffer_dir"])
    tasks = buffer.load_tasks(round_id=round_id)
    executions = buffer.load_executions(round_id=round_id)
    blueprints = buffer.load_blueprints(round_id=round_id)
    if not blueprints:
        raise ValueError("No blueprints found. Run baseline first.")

    state = build_solver_state_summary(round_id, tasks, executions)
    scorer = make_scorer_service(config, root)
    scored = scorer.score_many(blueprints, state)
    source_pool = build_source_pool(scored, float(config["source_quantile"]))
    frontier_pool = build_frontier_pool(scored, float(config["frontier_quantile"]))
    encoder = BlueprintEncoder(latent_dim=int(config["latent_dim"]))

    pairing_strategy = config.get("pairing_strategy", "nearest")
    if pairing_strategy == "diversity_aware":
        diversity_weight = float(config.get("diversity_weight", 1.0))
        pairs = diversity_aware_pairing(
            source_pool, frontier_pool, encoder, round_id=round_id, diversity_weight=diversity_weight
        )
    elif pairing_strategy == "ot":
        pairs = ot_pairing(source_pool, frontier_pool, encoder, round_id=round_id)
    else:
        pairs = nearest_pairing(source_pool, frontier_pool, encoder, round_id=round_id)

    buffer.replace_latent_pairs(pairs)

    pairs_path = root / config["pairs_path"]
    pairs_path.parent.mkdir(parents=True, exist_ok=True)
    pairs_path.unlink(missing_ok=True)
    append_jsonl(pairs_path, [pair.to_dict() for pair in pairs])

    costs = [pair.cost for pair in pairs]
    return {
        "round_id": round_id,
        "scorer_type": config.get("scorer_type", "heuristic"),
        "scorer_checkpoint": config.get("scorer_checkpoint", ""),
        "pairing_strategy": pairing_strategy,
        "diversity_weight": config.get("diversity_weight", 1.0) if pairing_strategy == "diversity_aware" else None,
        "blueprints": len(blueprints),
        "source_pool": len(source_pool),
        "frontier_pool": len(frontier_pool),
        "pairs": len(pairs),
        "latent_dim": int(config["latent_dim"]),
        "mean_cost": sum(costs) / len(costs) if costs else 0.0,
        "max_cost": max(costs) if costs else 0.0,
        "pairs_path": str(pairs_path.relative_to(root)),
    }


def export_flow_training_records(config: dict[str, Any], root: Path) -> dict[str, Any]:
    pair_path = root / config["pairs_path"]
    pairs = [LatentPairRecord.from_dict(row) for row in read_jsonl(pair_path)]
    if not pairs:
        raise ValueError("No latent pairs found. Run export_flow_pairs first.")

    records = build_flow_training_records(pairs, steps_per_pair=int(config["steps_per_pair"]))
    buffer = TaskBuffer(root / config["buffer_dir"])
    buffer.replace_flow_training_records(records)

    output_path = root / config["training_records_path"]
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.unlink(missing_ok=True)
    append_jsonl(output_path, [record.to_dict() for record in records])

    return {
        "pairs": len(pairs),
        "records": len(records),
        "steps_per_pair": int(config["steps_per_pair"]),
        "training_records_path": str(output_path.relative_to(root)),
    }
