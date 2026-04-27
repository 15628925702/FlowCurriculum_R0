"""Curriculum phase portrait visualization."""
from __future__ import annotations

from pathlib import Path
from typing import Any


def plot_curriculum_phase_portrait(
    ablation_results: list[dict[str, Any]],
    output_path: Path,
) -> None:
    """Plot curriculum phase portrait: learning gain vs saturation delay.

    Args:
        ablation_results: List of ablation results with metrics
        output_path: Path to save the plot
    """
    try:
        import matplotlib.pyplot as plt
    except ImportError:
        print("matplotlib not installed, skipping visualization")
        return

    fig, ax = plt.subplots(figsize=(10, 6))

    for result in ablation_results:
        if not result.get("success"):
            continue

        metrics = result.get("metrics", {})
        name = result.get("name", "unknown")

        learning_gain_eff = metrics.get("learning_gain_efficiency")
        saturation_delay = metrics.get("saturation_delay")

        if learning_gain_eff is not None and saturation_delay is not None:
            ax.scatter(saturation_delay, learning_gain_eff, s=100, alpha=0.7, label=name)
            ax.annotate(name, (saturation_delay, learning_gain_eff),
                       xytext=(5, 5), textcoords="offset points", fontsize=8)

    ax.set_xlabel("Saturation Delay (rounds)", fontsize=12)
    ax.set_ylabel("Learning Gain Efficiency", fontsize=12)
    ax.set_title("Curriculum Phase Portrait", fontsize=14, fontweight="bold")
    ax.grid(True, alpha=0.3)
    ax.legend(bbox_to_anchor=(1.05, 1), loc="upper left", fontsize=8)

    plt.tight_layout()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(output_path, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"Phase portrait saved to {output_path}")
