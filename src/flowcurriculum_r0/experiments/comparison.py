"""Ablation result comparison and analysis."""
from __future__ import annotations

from pathlib import Path
from typing import Any

from flowcurriculum_r0.common.jsonl import read_jsonl


def compare_ablation_results(
    results: list[dict[str, Any]],
) -> dict[str, Any]:
    """Compare ablation results and identify key differences.

    Args:
        results: List of ablation results with metrics

    Returns:
        Comparison summary with rankings and deltas
    """
    if not results:
        return {}

    # Extract metrics
    comparisons = []
    for result in results:
        if not result.get("success"):
            continue

        metrics = result.get("metrics", {})
        comparisons.append({
            "name": result.get("name"),
            "description": result.get("description"),
            "learning_gain_efficiency": metrics.get("learning_gain_efficiency", 0.0),
            "saturation_delay": metrics.get("saturation_delay", 0),
            "coverage_entropy": metrics.get("coverage_entropy", 0.0),
            "frontier_alignment": metrics.get("frontier_alignment", 0.0),
        })

    if not comparisons:
        return {}

    # Rank by learning gain efficiency
    ranked = sorted(comparisons, key=lambda x: x["learning_gain_efficiency"], reverse=True)

    # Compute deltas from best
    best = ranked[0]
    for item in ranked:
        item["efficiency_delta"] = item["learning_gain_efficiency"] - best["learning_gain_efficiency"]
        item["delay_delta"] = item["saturation_delay"] - best["saturation_delay"]

    return {
        "ranked_by_efficiency": ranked,
        "best_configuration": best["name"],
        "worst_configuration": ranked[-1]["name"],
        "efficiency_range": best["learning_gain_efficiency"] - ranked[-1]["learning_gain_efficiency"],
    }


def generate_ablation_report(
    results_path: Path,
    output_path: Path,
) -> None:
    """Generate markdown ablation report.

    Args:
        results_path: Path to ablation_results.jsonl
        output_path: Path to save markdown report
    """
    results = list(read_jsonl(results_path))
    comparison = compare_ablation_results(results)

    if not comparison:
        print("No valid results to compare")
        return

    ranked = comparison["ranked_by_efficiency"]

    # Generate markdown
    lines = [
        "# Ablation Study Results",
        "",
        f"**Best Configuration**: {comparison['best_configuration']}",
        f"**Worst Configuration**: {comparison['worst_configuration']}",
        f"**Efficiency Range**: {comparison['efficiency_range']:.6f}",
        "",
        "## Rankings by Learning Gain Efficiency",
        "",
        "| Rank | Configuration | Efficiency | Delay | Δ Efficiency | Δ Delay |",
        "|------|---------------|------------|-------|--------------|---------|",
    ]

    for i, item in enumerate(ranked, 1):
        lines.append(
            f"| {i} | {item['name']} | {item['learning_gain_efficiency']:.6f} | "
            f"{item['saturation_delay']} | {item['efficiency_delta']:+.6f} | "
            f"{item['delay_delta']:+d} |"
        )

    lines.extend([
        "",
        "## Configuration Details",
        "",
    ])

    for item in ranked:
        lines.extend([
            f"### {item['name']}",
            "",
            f"**Description**: {item['description']}",
            "",
            f"- Learning Gain Efficiency: {item['learning_gain_efficiency']:.6f}",
            f"- Saturation Delay: {item['saturation_delay']} rounds",
            f"- Coverage Entropy: {item['coverage_entropy']:.3f}",
            f"- Frontier Alignment: {item['frontier_alignment']:.3f}",
            "",
        ])

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text("\n".join(lines))
    print(f"Ablation report saved to {output_path}")
