from __future__ import annotations

from collections import Counter, defaultdict

from flowcurriculum_r0.schemas import SolverStateSummary, TaskExecutionRecord, TaskRecord


def build_solver_state_summary(
    round_id: int, tasks: list[TaskRecord], executions: list[TaskExecutionRecord]
) -> SolverStateSummary:
    if not executions:
        return SolverStateSummary(round_id=round_id, overall_accuracy=0.0)

    execution_by_task = {execution.task_id: execution for execution in executions}
    total_success = sum(1 for execution in executions if execution.success)
    overall_accuracy = total_success / len(executions)

    bucket_totals: dict[str, int] = defaultdict(int)
    bucket_success: dict[str, int] = defaultdict(int)
    depth_totals: dict[str, int] = defaultdict(int)
    depth_success: dict[str, int] = defaultdict(int)
    error_histogram = Counter()

    for task in tasks:
        execution = execution_by_task.get(task.task_id)
        if execution is None:
            continue
        bucket = task.spec.domain
        bucket_totals[bucket] += 1
        bucket_success[bucket] += int(execution.success)
        depth = str(len(task.gold_calls))
        depth_totals[depth] += 1
        depth_success[depth] += int(execution.success)
        error_histogram[execution.error_type.value] += 1

    bucket_accuracy = {
        bucket: bucket_success[bucket] / total for bucket, total in bucket_totals.items()
    }
    coverage_gaps = {bucket: 1.0 - accuracy for bucket, accuracy in bucket_accuracy.items()}
    tool_depth_weakness = {
        depth: 1.0 - (depth_success[depth] / total) for depth, total in depth_totals.items()
    }

    return SolverStateSummary(
        round_id=round_id,
        overall_accuracy=overall_accuracy,
        bucket_accuracy=bucket_accuracy,
        error_histogram=dict(error_histogram),
        coverage_gaps=coverage_gaps,
        tool_depth_weakness=tool_depth_weakness,
    )
