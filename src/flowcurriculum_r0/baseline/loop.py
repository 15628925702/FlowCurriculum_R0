from __future__ import annotations

from flowcurriculum_r0.schemas import (
    ErrorType,
    TaskExecutionRecord,
    TaskRecord,
    TaskSpec,
    ToolCall,
    ToolSpec,
)


def run_baseline_round(
    round_id: int, task_count: int
) -> tuple[list[TaskRecord], list[TaskExecutionRecord]]:
    tasks = [_make_task(round_id, idx) for idx in range(task_count)]
    executions = [_solve_task(task) for task in tasks]
    return tasks, executions


def _make_task(round_id: int, idx: int) -> TaskRecord:
    domain = ["travel", "finance", "calendar"][idx % 3]
    menu = [
        ToolSpec(name="search", description="Search for facts", parameters={"query": "string"}),
        ToolSpec(name="calculate", description="Compute numeric results", parameters={"expr": "string"}),
        ToolSpec(name="lookup", description="Lookup structured records", parameters={"key": "string"}),
    ]
    if domain == "finance":
        gold = [ToolCall(name="calculate", arguments={"expr": f"{idx}+{round_id}"})]
        query = f"Exactly compute the synthetic finance value for item {idx}."
    elif domain == "calendar":
        gold = [ToolCall(name="lookup", arguments={"key": f"event-{idx}"})]
        query = f"Find the calendar event for item {idx} before the deadline."
    else:
        gold = [ToolCall(name="search", arguments={"query": f"travel item {idx}"})]
        query = f"Search the travel record for item {idx}."

    if idx % 5 == 0:
        gold = [
            gold[0],
            ToolCall(name="lookup", arguments={"key": f"cross-check-{idx}"}),
        ]
        query = f"{query} Then cross-check the result using the structured record."

    return TaskRecord(
        task_id=f"base-r{round_id}-{idx:04d}",
        round_id=round_id,
        query=query,
        tool_menu=menu,
        gold_calls=gold,
        spec=TaskSpec(domain=domain, context_type="synthetic", source="baseline"),
    )


def _solve_task(task: TaskRecord) -> TaskExecutionRecord:
    call_depth = len(task.gold_calls)
    success = _synthetic_success(task.spec.domain, task.round_id, call_depth)
    return TaskExecutionRecord(
        task_id=task.task_id,
        round_id=task.round_id,
        solver_id="solver-smoke-v0",
        success=success,
        reward=1.0 if success else 0.0,
        error_type=ErrorType.NONE if success else ErrorType.GROUNDING,
        steps=len(task.gold_calls),
        trace=[{"gold_tool": call.name} for call in task.gold_calls],
    )


def _synthetic_success(domain: str, round_id: int, call_depth: int) -> bool:
    if call_depth > 1 and round_id < 3:
        return False
    if domain == "calendar" and round_id < 2:
        return False
    return True
