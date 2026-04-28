#!/usr/bin/env python3
"""Run large-scale FlowCurriculum experiment."""
import argparse
import json
from pathlib import Path

from flowcurriculum_r0.baseline.flowcurriculum_complete import run_flowcurriculum_complete


def main():
    parser = argparse.ArgumentParser(description="Run large-scale FlowCurriculum")
    parser.add_argument("--config", type=str, required=True, help="Config file path")
    parser.add_argument("--output", type=str, default="runs/large_scale", help="Output directory")
    parser.add_argument("--use-strict-verifier", action="store_true", help="Use strict verifier with failure rate")
    parser.add_argument("--failure-rate", type=float, default=0.3, help="Random failure rate (0.0-1.0)")
    parser.add_argument("--use-humaneval", action="store_true", help="Use HumanEval benchmark tasks")
    parser.add_argument("--humaneval-tasks", type=int, default=100, help="Number of HumanEval tasks to use")
    args = parser.parse_args()

    config_path = Path(args.config)
    config = json.loads(config_path.read_text())

    # Apply strict verifier settings
    if args.use_strict_verifier:
        if "verifier" not in config:
            config["verifier"] = {}
        config["verifier"]["strict"] = True
        config["verifier"]["failure_rate"] = args.failure_rate

    # Apply HumanEval settings
    if args.use_humaneval:
        config["use_humaneval"] = True
        config["humaneval_tasks"] = args.humaneval_tasks

    root = Path.cwd()

    print("=" * 80)
    print("Large-Scale FlowCurriculum Experiment")
    print("=" * 80)
    print(f"Config: {config_path}")
    print(f"Output: {args.output}")
    print(f"Rounds: {config.get('num_rounds')}")
    print(f"Tasks per round: {config.get('tasks_per_round')}")
    print(f"Total tasks: {config.get('num_rounds') * config.get('tasks_per_round')}")
    if args.use_strict_verifier:
        print(f"Strict Verifier: Enabled (failure_rate={args.failure_rate})")
    if args.use_humaneval:
        print(f"HumanEval: Enabled ({args.humaneval_tasks} tasks)")
    print()
    print("This experiment will:")
    print("  1. Generate tasks using LLM")
    print("  2. Solve tasks using LLM")
    print("  3. Verify results")
    print("  4. Train Solver with GRPO")
    print("  5. Collect curriculum metrics")
    print()

    # Run experiment
    result = run_flowcurriculum_complete(config, root)

    # Save results
    output_dir = Path(args.output)
    output_dir.mkdir(parents=True, exist_ok=True)

    result_path = output_dir / "experiment_results.json"
    result_path.write_text(json.dumps(result, indent=2))

    print()
    print("=" * 80)
    print("Experiment Complete")
    print("=" * 80)
    print(f"Total tasks: {result['total_tasks']}")
    print(f"Accepted tasks: {result['accepted_tasks']}")
    print(f"Acceptance rate: {result['acceptance_rate']:.1%}")
    print(f"Results saved to: {result_path}")
    print()


if __name__ == "__main__":
    main()
