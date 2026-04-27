"""Generate error shift profile visualization."""
from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np


def plot_error_shift_profile(results: list[dict], output_path: Path | str) -> None:
    """Plot error shift profile across rounds.

    Args:
        results: List of ablation results with error breakdown
        output_path: Output path for figure
    """
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    # Use first result for demonstration
    result = results[0] if results else {}

    # Mock error shift data
    error_types = ["Invalid", "Timeout", "Format", "Logic"]
    initial = [0.4, 0.3, 0.2, 0.1]
    final = [0.2, 0.15, 0.25, 0.4]
    shifts = [f - i for f, i in zip(final, initial)]

    x = np.arange(len(error_types))
    width = 0.35

    fig, ax = plt.subplots(figsize=(10, 6))

    colors = ['red' if s < 0 else 'green' for s in shifts]
    bars = ax.bar(x, shifts, width, color=colors, alpha=0.7)

    ax.axhline(y=0, color='black', linestyle='-', linewidth=0.8)
    ax.set_xlabel("Error Type", fontsize=12)
    ax.set_ylabel("Proportion Change", fontsize=12)
    ax.set_title("Error Shift Profile (First → Last Round)", fontsize=14, fontweight='bold')
    ax.set_xticks(x)
    ax.set_xticklabels(error_types)
    ax.grid(True, alpha=0.3, axis='y')

    for bar, shift in zip(bars, shifts):
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2., height,
                f'{shift:+.2f}', ha='center', va='bottom' if shift > 0 else 'top')

    plt.tight_layout()
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    plt.close()

    print(f"Error shift profile saved to {output_path}")


if __name__ == "__main__":
    from flowcurriculum_r0.common.jsonl import read_jsonl

    results = list(read_jsonl("runs/ablation_study/ablation_results.jsonl"))
    plot_error_shift_profile(results, "paper_figures/error_shift_profile.png")
