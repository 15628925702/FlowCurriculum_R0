from __future__ import annotations

from collections import Counter, defaultdict

from flowcurriculum_r0.schemas import DifficultyLabelRecord, TaskExecutionRecord, TaskRecord


def build_delayed_gain_labels(
    current_tasks: list[TaskRecord],
    current_executions: list[TaskExecutionRecord],
    next_tasks: list[TaskRecord],
    next_executions: list[TaskExecutionRecord],
) -> list[DifficultyLabelRecord]:
    current_acc = _accuracy_by_domain(current_tasks, current_executions)
    next_acc = _accuracy_by_domain(next_tasks, next_executions)
    current_invalid = _error_rate_by_domain(current_tasks, current_executions, {"invalid"})
    next_invalid = _error_rate_by_domain(next_tasks, next_executions, {"invalid"})
    current_semantic = _error_rate_by_domain(current_tasks, current_executions, {"semantic", "grounding"})
    next_semantic = _error_rate_by_domain(next_tasks, next_executions, {"semantic", "grounding"})

    labels = []
    for task in current_tasks:
        domain = task.spec.domain
        bucket_gain = next_acc.get(domain, current_acc.get(domain, 0.0)) - current_acc.get(domain, 0.0)
        invalid_delta = current_invalid.get(domain, 0.0) - next_invalid.get(domain, 0.0)
        semantic_fix_delta = current_semantic.get(domain, 0.0) - next_semantic.get(domain, 0.0)
        delayed_gain = bucket_gain - 0.5 * invalid_delta + 0.25 * semantic_fix_delta
        labels.append(
            DifficultyLabelRecord(
                task_id=task.task_id,
                round_id=task.round_id,
                domain=domain,
                delayed_gain=delayed_gain,
                bucket_gain=bucket_gain,
                invalid_delta=invalid_delta,
                semantic_fix_delta=semantic_fix_delta,
            )
        )
    return labels


def _accuracy_by_domain(
    tasks: list[TaskRecord], executions: list[TaskExecutionRecord]
) -> dict[str, float]:
    execution_by_task = {execution.task_id: execution for execution in executions}
    totals: dict[str, int] = defaultdict(int)
    successes: dict[str, int] = defaultdict(int)
    for task in tasks:
        execution = execution_by_task.get(task.task_id)
        if execution is None:
            continue
        domain = task.spec.domain
        totals[domain] += 1
        successes[domain] += int(execution.success)
    return {
        domain: successes[domain] / total for domain, total in totals.items() if total
    }


def _error_rate_by_domain(
    tasks: list[TaskRecord],
    executions: list[TaskExecutionRecord],
    error_types: set[str],
) -> dict[str, float]:
    execution_by_task = {execution.task_id: execution for execution in executions}
    totals = Counter()
    errors = Counter()
    for task in tasks:
        execution = execution_by_task.get(task.task_id)
        if execution is None:
            continue
        domain = task.spec.domain
        totals[domain] += 1
        errors[domain] += int(execution.error_type.value in error_types)
    return {domain: errors[domain] / total for domain, total in totals.items() if total}
