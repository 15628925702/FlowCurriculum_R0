"""Ablation study framework for FlowCurriculum-R0."""
from __future__ import annotations

from pathlib import Path
from typing import Any

from flowcurriculum_r0.common.config import load_config
from flowcurriculum_r0.common.jsonl import write_jsonl


def run_ablation_study(
    base_config_path: Path,
    ablation_configs: list[dict[str, Any]],
    output_dir: Path,
) -> dict[str, Any]:
    """Run ablation study with multiple configurations.

    Args:
        base_config_path: Path to base configuration
        ablation_configs: List of ablation configurations with:
            - name: Ablation name
            - modifications: Dict of config modifications
        output_dir: Output directory for results

    Returns:
        Summary of ablation results
    """
    base_config = load_config(base_config_path)
    results = []

    for ablation in ablation_configs:
        name = ablation["name"]
        modifications = ablation["modifications"]

        # Create modified config
        config = {**base_config, **modifications}
        config["run_name"] = f"ablation_{name}"

        # Run experiment (placeholder - will be implemented)
        result = {
            "name": name,
            "config": config,
            "modifications": modifications,
            "metrics": {},  # Will be filled by actual experiment
        }
        results.append(result)

    # Save results
    output_dir.mkdir(parents=True, exist_ok=True)
    write_jsonl(output_dir / "ablation_results.jsonl", results)

    return {
        "ablations": len(results),
        "output_dir": str(output_dir),
        "results": results,
    }


def define_ablation_configs() -> list[dict[str, Any]]:
    """Define the 6 key ablation configurations from design doc section 7.4."""
    return [
        {
            "name": "no_flow_richer_scorer_only",
            "description": "去掉 flow，只保留 richer scorer",
            "modifications": {
                "sampler_type": "frontier_replay",
                "scorer_type": "learned",
                "use_flow": False,
            },
        },
        {
            "name": "no_richer_scorer_passatk_only",
            "description": "去掉 richer scorer，只用原始 pass@K",
            "modifications": {
                "scorer_type": "heuristic",
                "use_richer_features": False,
            },
        },
        {
            "name": "no_novelty_term",
            "description": "去掉 novelty term",
            "modifications": {
                "scorer_novelty_weight": 0.0,
            },
        },
        {
            "name": "no_semantic_features",
            "description": "去掉 repairability / semantic fragility 特征",
            "modifications": {
                "exclude_features": ["repairability", "semantic_fragility"],
            },
        },
        {
            "name": "nearest_pairing_not_ot",
            "description": "用 nearest-neighbor pairing 代替 OT pairing",
            "modifications": {
                "pairing_strategy": "nearest",
            },
        },
        {
            "name": "discrete_bucket_not_flow",
            "description": "用 discrete bucket scheduler 代替 continuous flow",
            "modifications": {
                "sampler_type": "bucket_scheduler",
                "use_flow": False,
            },
        },
    ]
