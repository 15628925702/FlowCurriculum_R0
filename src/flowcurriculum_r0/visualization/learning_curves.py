"""Generate learning curves visualization."""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib.pyplot as plt


def plot_learning_curves(results: list[dict], output_path: Path | str) -> None:
    """Plot learning curves for ablation study.

    Args:
        results: List of ablation results
        output_path: Output path for figure
    """
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    fig, ax = plt.subplots(figsize=(10, 6))

    for result in results:
        name = result.get("name", "unknown")
        metrics = result.get("metrics", {})
        accuracy_by_round = metrics.get("accuracy_by_round", {})

        if not accuracy_by_round:
            continue

        rounds = sorted([int(r) for r in accuracy_by_round.keys()])
        accuracies = [accuracy_by_round[str(r)] for r in rounds]

        label = name.replace("_", " ").title()
        ax.plot(rounds, accuracies, marker='o', label=label, linewidth=2)

    ax.set_xlabel("Round", fontsize=12)
    ax.set_ylabel("Acceptance Rate", fontsize=12)
    ax.set_title("Learning Curves: Ablation Study", fontsize=14, fontweight='bold')
    ax.legend(loc='best', fontsize=9)
    ax.grid(True, alpha=0.3)
    ax.set_ylim([0, 1.05])

    plt.tight_layout()
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    plt.close()

    print(f"Learning curves saved to {output_path}")


if __name__ == "__main__":
    from flowcurriculum_r0.common.jsonl import read_jsonl

    results = list(read_jsonl("runs/ablation_study/ablation_results.jsonl"))
    plot_learning_curves(results, "paper_figures/learning_curves.png")
