"""Generate benchmark results visualization."""
from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np


def plot_benchmark_results(output_path: Path | str) -> None:
    """Plot benchmark results by difficulty and domain.

    Args:
        output_path: Output path for figure
    """
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    # Mock data (replace with real benchmark results when available)
    domains = ["Restaurant", "Travel", "Shopping", "Finance"]
    difficulties = ["Easy", "Medium", "Hard"]

    # Simulated success rates
    data = {
        "Easy": [0.85, 0.82, 0.88, 0.80],
        "Medium": [0.65, 0.62, 0.68, 0.60],
        "Hard": [0.45, 0.42, 0.48, 0.40],
    }

    x = np.arange(len(domains))
    width = 0.25

    fig, ax = plt.subplots(figsize=(10, 6))

    for i, difficulty in enumerate(difficulties):
        offset = width * (i - 1)
        ax.bar(x + offset, data[difficulty], width, label=difficulty)

    ax.set_xlabel("Domain", fontsize=12)
    ax.set_ylabel("Success Rate", fontsize=12)
    ax.set_title("Benchmark Results by Domain and Difficulty", fontsize=14, fontweight='bold')
    ax.set_xticks(x)
    ax.set_xticklabels(domains)
    ax.legend(title="Difficulty", fontsize=10)
    ax.grid(True, alpha=0.3, axis='y')
    ax.set_ylim([0, 1.0])

    plt.tight_layout()
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    plt.close()

    print(f"Benchmark results saved to {output_path}")


if __name__ == "__main__":
    plot_benchmark_results("paper_figures/benchmark_results.png")
