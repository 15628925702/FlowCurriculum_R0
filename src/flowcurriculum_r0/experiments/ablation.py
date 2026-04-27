"""Ablation study framework for FlowCurriculum-R0."""
from __future__ import annotations

import subprocess
from pathlib import Path
from typing import Any

from flowcurriculum_r0.common.config import load_config
from flowcurriculum_r0.common.jsonl import read_jsonl, write_jsonl
from flowcurriculum_r0.visualization.curriculum_portrait import (
    plot_curriculum_phase_portrait,
)


def run_ablation_study(
    base_config_path: Path,
    ablation_configs: list[dict[str, Any]],
    output_dir: Path,
    root: Path,
) -> dict[str, Any]:
    """Run ablation study with multiple configurations."""
    base_config = load_config(base_config_path)
    results = []

    for ablation in ablation_configs:
        name = ablation["name"]
        modifications = ablation["modifications"]

        # Create modified config
        config = {**base_config, **modifications}
        config["run_name"] = f"ablation_{name}"
        config["buffer_dir"] = f"data/buffers/ablation_{name}"

        # Save modified config
        config_path = output_dir / f"config_{name}.json"
        config_path.parent.mkdir(parents=True, exist_ok=True)
        import json
        config_path.write_text(json.dumps(config, indent=2))

        # Run curriculum
        print(f"\nRunning ablation: {name}")
        print(f"  Description: {ablation['description']}")

        result = _run_curriculum_experiment(config_path, root)

        result.update({
            "name": name,
            "description": ablation["description"],
            "modifications": modifications,
        })
        results.append(result)

    # Save results
    write_jsonl(output_dir / "ablation_results.jsonl", results)

    # Generate phase portrait
    plot_path = output_dir / "curriculum_phase_portrait.png"
    plot_curriculum_phase_portrait(results, plot_path)

    # Generate comparison report
    from flowcurriculum_r0.experiments.comparison import generate_ablation_report
    report_path = output_dir / "ablation_report.md"
    generate_ablation_report(output_dir / "ablation_results.jsonl", report_path)

    return {
        "ablations": len(results),
        "output_dir": str(output_dir),
        "results": results,
    }


def _run_curriculum_experiment(config_path: Path, root: Path) -> dict[str, Any]:
    """Run single curriculum experiment and collect metrics."""
    try:
        # Run curriculum
        cmd = ["python", "scripts/run_flow_curriculum.py", "--config", str(config_path)]
        result = subprocess.run(
            cmd,
            cwd=root,
            capture_output=True,
            text=True,
            timeout=300,
            env={"PYTHONPATH": "src"},
        )

        if result.returncode != 0:
            return {
                "success": False,
                "error": result.stderr,
            }

        # Parse metrics from output
        metrics = _parse_curriculum_metrics(result.stdout)

        return {
            "success": True,
            "metrics": metrics,
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
        }


def _parse_curriculum_metrics(output: str) -> dict[str, Any]:
    """Parse curriculum metrics from script output."""
    import json
    from flowcurriculum_r0.metrics.curriculum_metrics import (
        compute_learning_gain_efficiency,
        compute_saturation_delay,
    )

    # Try to parse JSON output
    for line in output.strip().split("\n"):
        line = line.strip()
        if line.startswith("{") and line.endswith("}"):
            try:
                data = json.loads(line)
                # Extract key metrics
                accuracy_by_round = data.get("buffer", {}).get("accuracy_by_round")
                tasks = data.get("tasks", 0)

                metrics = {
                    "frontier_alignment": data.get("frontier_alignment"),
                    "coverage_entropy": data.get("coverage_entropy"),
                    "sampled_blueprints": data.get("sampled_blueprints"),
                    "tasks": tasks,
                    "accuracy_by_round": accuracy_by_round,
                    "sampler_type": data.get("sampler_type"),
                    "scorer_type": data.get("scorer_type"),
                }

                # Compute curriculum-centric metrics
                if accuracy_by_round and tasks:
                    metrics["learning_gain_efficiency"] = compute_learning_gain_efficiency(
                        accuracy_by_round, tasks
                    )
                    metrics["saturation_delay"] = compute_saturation_delay(accuracy_by_round)

                return metrics
            except json.JSONDecodeError:
                continue

    return


def define_ablation_configs() -> list[dict[str, Any]]:
    """Define the 6 key ablation configurations from design doc section 7.4."""
    return [
        {
            "name": "no_flow_richer_scorer_only",
            "description": "去掉 flow，只保留 richer scorer",
            "modifications": {
                "sampler_type": "frontier_replay",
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
