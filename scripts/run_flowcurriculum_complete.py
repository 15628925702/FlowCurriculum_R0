#!/usr/bin/env python3
"""Run complete FlowCurriculum-R0 experiment."""
import json
import sys
from pathlib import Path

# Add src to path
root = Path(__file__).parent.parent
sys.path.insert(0, str(root / "src"))

from flowcurriculum_r0.baseline.flowcurriculum_complete import run_flowcurriculum_complete


def main():
    """Run complete FlowCurriculum-R0."""
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", type=str, default=None)
    args = parser.parse_args()

    if args.config:
        config_path = Path(args.config) if Path(args.config).is_absolute() else root / args.config
    else:
        config_path = root / "configs" / "flowcurriculum_complete_test.json"

    print(f"Loading config from {config_path}")
    with open(config_path) as f:
        config = json.load(f)

    print(f"\n=== FlowCurriculum-R0 Complete ===")
    print(f"Rounds: {config['num_rounds']}")
    print(f"Tasks per round: {config['tasks_per_round']}")
    print(f"Warmup rounds: {config['warmup_rounds']}")
    print(f"Use flow: {config['use_flow']}")
    print(f"Domain: {config['domain']}")

    results = run_flowcurriculum_complete(config, root)

    print(f"\n=== Results ===")
    print(json.dumps(results, indent=2))

    # Save results
    output_dir = root / "runs" / config["run_name"]
    output_dir.mkdir(parents=True, exist_ok=True)

    results_path = output_dir / "experiment_results.json"
    with open(results_path, "w") as f:
        json.dump(results, f, indent=2)

    print(f"\nResults saved to {results_path}")


if __name__ == "__main__":
    main()
