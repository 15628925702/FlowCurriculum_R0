"""Benchmark suite for FlowCurriculum evaluation."""
from __future__ import annotations

from pathlib import Path
from typing import Any


class BenchmarkSuite:
    """Benchmark suite for curriculum evaluation."""

    def __init__(self, name: str, tasks: list[dict[str, Any]]):
        """Initialize benchmark.

        Args:
            name: Benchmark name
            tasks: List of benchmark tasks
        """
        self.name = name
        self.tasks = tasks

    def evaluate(
        self,
        solver_fn: callable,
        verifier_fn: callable,
    ) -> dict[str, Any]:
        """Evaluate solver on benchmark.

        Args:
            solver_fn: Solver function
            verifier_fn: Verifier function

        Returns:
            Evaluation metrics
        """
        results = []

        for task in self.tasks:
            # Solve
            execution = solver_fn(task["prompt"])

            # Verify
            verification = verifier_fn(task, execution)

            results.append({
                "task_id": task["task_id"],
                "success": execution["success"],
                "accepted": verification["accepted"],
                "error_type": verification.get("error_type"),
            })

        # Compute metrics
        total = len(results)
        accepted = sum(1 for r in results if r["accepted"])
        success_rate = accepted / total if total > 0 else 0.0

        # Error breakdown
        error_counts = {}
        for r in results:
            if not r["accepted"]:
                error_type = r.get("error_type", "unknown")
                error_counts[error_type] = error_counts.get(error_type, 0) + 1

        return {
            "benchmark": self.name,
            "total_tasks": total,
            "accepted_tasks": accepted,
            "success_rate": success_rate,
            "error_breakdown": error_counts,
            "results": results,
        }


def load_benchmark(name: str, data_dir: Path | str) -> BenchmarkSuite:
    """Load benchmark from data directory.

    Args:
        name: Benchmark name
        data_dir: Data directory

    Returns:
        Benchmark suite
    """
    from flowcurriculum_r0.common.jsonl import read_jsonl

    data_dir = Path(data_dir)
    benchmark_path = data_dir / f"{name}.jsonl"
    if not benchmark_path.exists():
        # Create synthetic benchmark
        tasks = _create_synthetic_benchmark(name)
    else:
        tasks = list(read_jsonl(benchmark_path))

    return BenchmarkSuite(name, tasks)


def _create_synthetic_benchmark(name: str) -> list[dict[str, Any]]:
    """Create synthetic benchmark tasks."""
    domains = ["restaurant", "travel", "shopping", "finance"]
    difficulties = ["easy", "medium", "hard"]

    tasks = []
    task_id = 0

    for domain in domains:
        for difficulty in difficulties:
            for i in range(5):  # 5 tasks per domain-difficulty
                tasks.append({
                    "task_id": f"{name}_{task_id:04d}",
                    "prompt": f"Generate a {difficulty} {domain} task",
                    "domain": domain,
                    "difficulty": difficulty,
                })
                task_id += 1

    return tasks
