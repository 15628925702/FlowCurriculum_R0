"""Pass@K multi-sampling scorer for richer difficulty feedback."""
from __future__ import annotations

from pathlib import Path
from typing import Any

from flowcurriculum_r0.common.jsonl import read_jsonl


def compute_passk_entropy(
    task_id: str,
    buffer_dir: Path,
    k: int = 5,
) -> float:
    """Compute pass@K entropy for a task.

    Args:
        task_id: Task identifier
        buffer_dir: Buffer directory containing executions
        k: Number of samples

    Returns:
        Entropy of pass@K outcomes (higher = more uncertain)
    """
    executions_path = buffer_dir / "executions.jsonl"
    if not executions_path.exists():
        return 0.0

    executions = [
        row for row in read_jsonl(executions_path)
        if row.get("task_id") == task_id
    ]

    if len(executions) < k:
        return 0.0

    # Take last k executions
    recent = executions[-k:]
    successes = sum(1 for ex in recent if ex.get("success", False))
    p_success = successes / k

    if p_success == 0.0 or p_success == 1.0:
        return 0.0

    # Binary entropy
    import math
    entropy = -p_success * math.log2(p_success) - (1 - p_success) * math.log2(1 - p_success)
    return entropy


def extract_passk_features(
    buffer_dir: Path,
    k: int = 5,
) -> list[dict[str, Any]]:
    """Extract pass@K features for all tasks in buffer.

    Args:
        buffer_dir: Buffer directory
        k: Number of samples

    Returns:
        List of feature records with pass@K entropy
    """
    tasks_path = buffer_dir / "tasks.jsonl"
    if not tasks_path.exists():
        return []

    tasks = list(read_jsonl(tasks_path))
    features = []

    for task in tasks:
        task_id = task.get("task_id")
        if not task_id:
            continue

        entropy = compute_passk_entropy(task_id, buffer_dir, k)

        features.append({
            "task_id": task_id,
            "passk_entropy": entropy,
            "k": k,
        })

    return features
