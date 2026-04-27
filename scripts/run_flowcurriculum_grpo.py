#!/usr/bin/env python3
"""Run FlowCurriculum with GRPO training."""
import argparse
import json
from pathlib import Path

from flowcurriculum_r0.baseline.flowcurriculum_loop import run_flowcurriculum_with_grpo


def main():
    parser = argparse.ArgumentParser(description="Run FlowCurriculum with GRPO")
    parser.add_argument("--config", type=str, required=True, help="Config file path")
    args = parser.parse_args()

    config_path = Path(args.config)
    config = json.loads(config_path.read_text())

    root = Path.cwd()

    print("=" * 60)
    print("FlowCurriculum with GRPO Training")
    print("=" * 60)
    print(f"Config: {config_path}")
    print(f"Rounds: {config.get('num_rounds')}")
    print(f"Tasks per round: {config.get('tasks_per_round')}")
    print(f"Use flow: {config.get('use_flow', False)}")
    print()

    result = run_flowcurriculum_with_grpo(config, root)

    print()
    print("=" * 60)
    print("Summary")
    print("=" * 60)
    print(f"Total tasks: {result['total_tasks']}")
    print(f"Accepted tasks: {result['accepted_tasks']}")
    print(f"Acceptance rate: {result['acceptance_rate']:.1%}")
    print(f"Flow-guided: {result['use_flow']}")
    print()


if __name__ == "__main__":
    main()
