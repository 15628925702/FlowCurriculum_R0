"""Error shift profile visualization."""
from __future__ import annotations

from pathlib import Path
from typing import Any


def plot_error_shift_profile(
    error_shift: dict[str, float],
    output_path: Path,
) -> None:
    """Plot error shift profile across rounds.

    Args:
        error_shift: Error type -> proportion change
        output_path: Path to save the plot
    """
    try:
        import matplotlib.pyplot as plt
    except ImportError:
        print("matplotlib not installed, skipping visualization")
        return

    if not error_shift:
        print("No error shift data to visualize")
        return

    error_types = list(error_shift.keys())
    shifts = list(error_shift.values())

    fig, ax = plt.subplots(figsize=(10, 6))

    colors = ["red" if s > 0 else "green" for s in shifts]
    ax.barh(error_types, shifts, color=colors, alpha=0.7)

    ax.axvline(0, color="black", linewidth=0.8, linestyle="--")
    ax.set_xlabel("Proportion Change", fontsize=12)
    ax.set_ylabel("Error Type", fontsize=12)
    ax.set_title("Error Shift Profile", fontsize=14, fontweight="bold")
    ax.grid(True, alpha=0.3, axis="x")

    plt.tight_layout()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(output_path, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"Error shift profile saved to {output_path}")


def plot_coverage_over_time(
    coverage_by_round: dict[str, float],
    output_path: Path,
) -> None:
    """Plot coverage entropy over time.

    Args:
        coverage_by_round: Round -> coverage entropy
        output_path: Path to save the plot
    """
    try:
        import matplotlib.pyplot as plt
    except ImportError:
        print("matplotlib not installed, skipping visualization")
        return

    if not coverage_by_round:
        print("No coverage data to visualize")
        return

    rounds = sorted(int(r) for r in coverage_by_round.keys())
    entropies = [coverage_by_round[str(r)] for r in rounds]

    fig, ax = plt.subplots(figsize=(10, 6))

    ax.plot(rounds, entropies, "o-", linewidth=2, markersize=8, color="blue", alpha=0.7)

    ax.set_xlabel("Round", fontsize=12)
    ax.set_ylabel("Coverage Entropy", fontsize=12)
    ax.set_title("Coverage Entropy Over Time", fontsize=14, fontweight="bold")
    ax.grid(True, alpha=0.3)

    plt.tight_layout()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(output_path, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"Coverage over time saved to {output_path}")
