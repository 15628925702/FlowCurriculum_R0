"""Tool-R0 baseline loop with LLM components."""
from __future__ import annotations

from pathlib import Path
from typing import Any

from flowcurriculum_r0.baseline.llm_generator import LLMGenerator
from flowcurriculum_r0.baseline.llm_solver import LLMSolver
from flowcurriculum_r0.baseline.verifier import SimpleVerifier
from flowcurriculum_r0.buffer.task_buffer import TaskBuffer
from flowcurriculum_r0.schemas import ErrorType, TaskExecutionRecord, TaskRecord, TaskSpec


def run_tool_r0_baseline(
    config: dict[str, Any],
    root: Path,
) -> dict[str, Any]:
    """Run Tool-R0 baseline loop.

    Args:
        config: Configuration
        root: Project root

    Returns:
        Run summary
    """
    buffer_dir = root / config.get("buffer_dir", "data/buffers/tool_r0")
    buffer = TaskBuffer(buffer_dir)

    generator = LLMGenerator(
        model=config.get("generator_model", "gpt-4"),
        temperature=config.get("generator_temperature", 0.7),
    )

    solver = LLMSolver(
        model=config.get("solver_model", "gpt-4"),
        temperature=config.get("solver_temperature", 0.0),
    )

    verifier = SimpleVerifier(
        strict=config.get("strict_verification", False),
    )

    num_rounds = config.get("num_rounds", 3)
    tasks_per_round = config.get("tasks_per_round", 10)

    for round_id in range(1, num_rounds + 1):
        print(f"\n=== Round {round_id} ===")

        for i in range(tasks_per_round):
            # Generate task
            task = generator.generate_task(
                domain=config.get("domain", "restaurant"),
            )

            # Solve task
            execution = solver.solve_task(task["prompt"])

            # Verify
            verification = verifier.verify_execution(task, execution)

            # Record
            task_record = TaskRecord(
                task_id=task["task_id"],
                round_id=round_id,
                query=task["prompt"],
                tool_menu=[],
                gold_calls=[],
                spec=TaskSpec(
                    domain=task.get("domain", "unknown"),
                    source=task.get("source", "llm_generator"),
                ),
                source=task.get("source", "llm_generator"),
            )

            execution_record = TaskExecutionRecord(
                task_id=task["task_id"],
                round_id=round_id,
                solver_id="llm_solver",
                success=execution["success"],
                reward=1.0 if execution["success"] else 0.0,
                error_type=ErrorType(verification.get("error_type", "none")) if verification.get("error_type") else ErrorType.NONE,
                steps=len(execution.get("steps", [])),
            )

            buffer.append_tasks([task_record])
            buffer.append_executions([execution_record])

            status = "✓" if verification["accepted"] else "✗"
            print(f"  Task {i+1}: {status} {task['prompt'][:50]}...")

    # Summary
    all_tasks = buffer.tasks.load()
    all_executions = buffer.executions.load()

    total_tasks = len(all_tasks)
    accepted_tasks = sum(1 for ex in all_executions if ex.success)
    acceptance_rate = accepted_tasks / total_tasks if total_tasks > 0 else 0.0

    return {
        "rounds": num_rounds,
        "total_tasks": total_tasks,
        "accepted_tasks": accepted_tasks,
        "acceptance_rate": acceptance_rate,
    }
