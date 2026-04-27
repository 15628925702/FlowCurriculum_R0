#!/usr/bin/env python
"""Evaluate curriculum effectiveness with comprehensive metrics."""
from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

from flowcurriculum_r0.buffer import TaskBuffer


def main() -> None:
    if len(sys.argv) < 2:
        print("Usage: evaluate_curriculum.py <buffer_path>")
        sys.exit(1)

    buffer_path = Path(sys.argv[1])
    buffer = TaskBuffer(buffer_path)

    tasks = buffer.load_tasks()
    executions = buffer.load_executions()
    blueprints = buffer.load_blueprints()

    if not tasks or not executions:
        print("No tasks or executions found")
        sys.exit(1)

    execution_map = {ex.task_id: ex for ex in executions}
    rounds = sorted(set(task.round_id for task in tasks))

    metrics = {
        "overall": _compute_overall_metrics(tasks, executions, blueprints),
        "by_round": {},
        "by_source": {},
        "learning_curve": [],
    }

    for round_id in rounds:
        round_tasks = [t for t in tasks if t.round_id == round_id]
        round_executions = [execution_map[t.task_id] for t in round_tasks if t.task_id in execution_map]
        round_blueprints = [bp for bp in blueprints if bp.round_id == round_id]
        metrics["by_round"][round_id] = _compute_round_metrics(round_tasks, round_executions, round_blueprints)

    for source in ["baseline", "flow_guided"]:
        source_tasks = [t for t in tasks if t.spec.source == source]
        source_executions = [execution_map[t.task_id] for t in source_tasks if t.task_id in execution_map]
        if source_tasks:
            metrics["by_source"][source] = _compute_source_metrics(source_tasks, source_executions)

    for round_id in rounds:
        cumulative_tasks = [t for t in tasks if t.round_id <= round_id]
        cumulative_executions = [execution_map[t.task_id] for t in cumulative_tasks if t.task_id in execution_map]
        success_rate = sum(1 for ex in cumulative_executions if ex.success) / len(cumulative_executions) if cumulative_executions else 0
        metrics["learning_curve"].append({
            "round_id": round_id,
            "cumulative_tasks": len(cumulative_tasks),
            "cumulative_success_rate": success_rate,
        })

    output_path = buffer_path.parent / "curriculum_evaluation.json"
    with output_path.open("w") as f:
        json.dump(metrics, f, indent=2)

    print(f"Curriculum evaluation completed")
    print(f"Overall success rate: {metrics['overall']['success_rate']:.3f}")
    print(f"Domain coverage: {metrics['overall']['domain_count']} domains")
    print(f"Results written to {output_path}")


def _compute_overall_metrics(tasks, executions, blueprints):
    execution_map = {ex.task_id: ex for ex in executions}
    success_count = sum(1 for ex in executions if ex.success)

    domains = set(t.spec.domain for t in tasks)
    domain_counts = Counter(t.spec.domain for t in tasks)

    call_depths = [bp.call_depth for bp in blueprints]
    menu_sizes = [bp.menu_size for bp in blueprints]

    return {
        "total_tasks": len(tasks),
        "total_executions": len(executions),
        "success_count": success_count,
        "success_rate": success_count / len(executions) if executions else 0,
        "domain_count": len(domains),
        "domain_distribution": dict(domain_counts),
        "avg_call_depth": sum(call_depths) / len(call_depths) if call_depths else 0,
        "avg_menu_size": sum(menu_sizes) / len(menu_sizes) if menu_sizes else 0,
    }


def _compute_round_metrics(tasks, executions, blueprints):
    success_count = sum(1 for ex in executions if ex.success)
    domains = set(t.spec.domain for t in tasks)
    sources = Counter(t.spec.source for t in tasks)

    return {
        "task_count": len(tasks),
        "success_count": success_count,
        "success_rate": success_count / len(executions) if executions else 0,
        "domain_count": len(domains),
        "source_distribution": dict(sources),
    }


def _compute_source_metrics(tasks, executions):
    success_count = sum(1 for ex in executions if ex.success)
    domains = Counter(t.spec.domain for t in tasks)

    return {
        "task_count": len(tasks),
        "success_count": success_count,
        "success_rate": success_count / len(executions) if executions else 0,
        "domain_distribution": dict(domains),
    }


if __name__ == "__main__":
    main()
