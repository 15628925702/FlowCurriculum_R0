"""Generate paper-ready figures from ablation results."""
from __future__ import annotations

from pathlib import Path

from flowcurriculum_r0.common.jsonl import read_jsonl
from flowcurriculum_r0.visualization.curriculum_portrait import (
    plot_curriculum_phase_portrait,
)


def generate_paper_figures(
    results_path: Path,
    output_dir: Path,
) -> None:
    """Generate all paper-ready figures.

    Args:
        results_path: Path to ablation_results.jsonl
        output_dir: Directory to save figures
    """
    results = list(read_jsonl(results_path))

    output_dir.mkdir(parents=True, exist_ok=True)

    # Figure 1: Curriculum phase portrait
    plot_curriculum_phase_portrait(
        results,
        output_dir / "fig1_phase_portrait.png",
    )

    print(f"Paper figures saved to {output_dir}")
    print("  - fig1_phase_portrait.png")


if __name__ == "__main__":
    import sys

    if len(sys.argv) < 2:
        print("Usage: python generate_paper_figures.py <ablation_results.jsonl> [output_dir]")
        sys.exit(1)

    results_path = Path(sys.argv[1])
    output_dir = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("paper_figures")

    generate_paper_figures(results_path, output_dir)
