#!/usr/bin/env python3
"""Run Tool-R0 baseline loop."""
import argparse
import json
from pathlib import Path

from flowcurriculum_r0.baseline.tool_r0_loop import run_tool_r0_baseline


def main():
    parser = argparse.ArgumentParser(description="Run Tool-R0 baseline")
    parser.add_argument("--config", type=str, required=True, help="Config file path")
    args = parser.parse_args()

    config_path = Path(args.config)
    config = json.loads(config_path.read_text())

    root = Path.cwd()

    print("=" * 60)
    print("Tool-R0 Baseline Loop")
    print("=" * 60)
    print(f"Config: {config_path}")
    print(f"Rounds: {config.get('num_rounds')}")
    print(f"Tasks per round: {config.get('tasks_per_round')}")
    print()

    result = run_tool_r0_baseline(config, root)

    print()
    print("=" * 60)
    print("Summary")
    print("=" * 60)
    print(f"Total tasks: {result['total_tasks']}")
    print(f"Accepted tasks: {result['accepted_tasks']}")
    print(f"Acceptance rate: {result['acceptance_rate']:.1%}")
    print()


if __name__ == "__main__":
    main()
