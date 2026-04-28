#!/usr/bin/env python3
"""Generate paper figures for FlowCurriculum-R0."""
import json
import matplotlib.pyplot as plt
from pathlib import Path


def plot_learning_curves(results_dir: Path, output_path: Path):
    """Plot learning curves comparing different methods."""
    experiments = {
        "Full System": results_dir / "stage2_tool_use_large_scale/experiment_results.json",
        "No Flow": results_dir / "ablation_no_flow/experiment_results.json",
        "Baseline": results_dir / "ablation_baseline/experiment_results.json",
    }

    plt.figure(figsize=(10, 6))

    for name, path in experiments.items():
        if path.exists():
            data = json.loads(path.read_text())
            acceptance_rate = data.get("acceptance_rate", 0)
            plt.bar(name, acceptance_rate * 100)

    plt.ylabel("Acceptance Rate (%)")
    plt.title("Tool-Use Task Success Rate Comparison")
    plt.ylim(0, 100)
    plt.grid(axis='y', alpha=0.3)

    plt.tight_layout()
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    print(f"Saved: {output_path}")


def generate_ablation_table(results_dir: Path, output_path: Path):
    """Generate ablation study table."""
    experiments = {
        "Full System": results_dir / "stage2_tool_use_large_scale/experiment_results.json",
        "No Flow": results_dir / "ablation_no_flow/experiment_results.json",
        "Baseline": results_dir / "ablation_baseline/experiment_results.json",
    }

    lines = ["# Ablation Study Results\n\n"]
    lines.append("| Method | Total Tasks | Accepted | Acceptance Rate | Delta |\n")
    lines.append("|--------|-------------|----------|-----------------|-------|\n")

    full_rate = None
    for name, path in experiments.items():
        if path.exists():
            data = json.loads(path.read_text())
            total = data.get("total_tasks", 0)
            accepted = data.get("accepted_tasks", 0)
            rate = data.get("acceptance_rate", 0)

            if name == "Full System":
                full_rate = rate
                delta = "-"
            else:
                delta = f"{(rate - full_rate) * 100:+.1f}%" if full_rate else "-"

            lines.append(f"| {name} | {total} | {accepted} | {rate:.1%} | {delta} |\n")

    output_path.write_text("".join(lines))
    print(f"Saved: {output_path}")


def main():
    results_dir = Path("runs")
    figures_dir = Path("paper_figures")
    figures_dir.mkdir(exist_ok=True)

    print("Generating paper figures...")

    # Learning curves
    plot_learning_curves(results_dir, figures_dir / "ablation_comparison.png")

    # Ablation table
    generate_ablation_table(results_dir, figures_dir / "ablation_table.md")

    print("\nDone! Figures saved to paper_figures/")


if __name__ == "__main__":
    main()
