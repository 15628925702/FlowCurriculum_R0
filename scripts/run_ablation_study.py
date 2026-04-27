"""Run ablation study experiments."""
import sys
from pathlib import Path

from flowcurriculum_r0.common.config import project_root
from flowcurriculum_r0.experiments.ablation import define_ablation_configs, run_ablation_study


def main():
    if len(sys.argv) < 2:
        print("Usage: python run_ablation_study.py <base_config.json>")
        sys.exit(1)

    root = project_root()
    base_config_path = root / sys.argv[1]
    output_dir = root / "runs" / "ablation_study"

    ablation_configs = define_ablation_configs()

    print(f"Running ablation study with {len(ablation_configs)} configurations:")
    for config in ablation_configs:
        print(f"  - {config['name']}: {config['description']}")

    result = run_ablation_study(base_config_path, ablation_configs, output_dir)

    print(f"\nAblation study completed:")
    print(f"  Ablations: {result['ablations']}")
    print(f"  Output: {result['output_dir']}")
    print(f"\nResults saved to: {output_dir / 'ablation_results.jsonl'}")


if __name__ == "__main__":
    main()
