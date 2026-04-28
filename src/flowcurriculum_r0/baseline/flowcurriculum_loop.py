"""End-to-end FlowCurriculum loop with GRPO training."""
from __future__ import annotations

from pathlib import Path
from typing import Any

from flowcurriculum_r0.baseline.llm_generator import LLMGenerator
from flowcurriculum_r0.baseline.llm_solver import LLMSolver
from flowcurriculum_r0.baseline.verifier import SimpleVerifier
from flowcurriculum_r0.buffer.task_buffer import TaskBuffer
from flowcurriculum_r0.schemas import ErrorType, TaskExecutionRecord, TaskRecord, TaskSpec
from flowcurriculum_r0.trainer.grpo_trainer import GRPOTrainer
from flowcurriculum_r0.verbalizer.generator_bridge import GeneratorBridge


def run_flowcurriculum_with_grpo(
    config: dict[str, Any],
    root: Path,
) -> dict[str, Any]:
    """Run FlowCurriculum with GRPO training.

    Args:
        config: Configuration
        root: Project root

    Returns:
        Run summary
    """
    buffer_dir = root / config.get("buffer_dir", "data/buffers/flowcurriculum")
    buffer = TaskBuffer(buffer_dir)

    # Tool-use mode
    use_tools = config.get("use_tools", False)
    api_simulator = None
    if use_tools:
        from flowcurriculum_r0.tools.api_simulator import APISimulator
        api_simulator = APISimulator(seed=config.get("seed", 42))

    # Components
    generator = LLMGenerator(
        model=config.get("generator_model", "gpt-4"),
        temperature=config.get("generator_temperature", 0.7),
        use_tools=use_tools,
    )
    bridge = GeneratorBridge(generator)

    solver = LLMSolver(
        model=config.get("solver_model", "gpt-4"),
        temperature=config.get("solver_temperature", 0.0),
        use_tools=use_tools,
    )

    # Verifier configuration
    verifier_config = config.get("verifier", {})
    verifier = SimpleVerifier(
        strict=verifier_config.get("strict", config.get("strict_verification", False)),
        failure_rate=verifier_config.get("failure_rate", 0.0),
        use_tools=use_tools,
    )

    grpo_trainer = GRPOTrainer(
        learning_rate=config.get("learning_rate", 1e-5),
        batch_size=config.get("batch_size", 8),
    )

    # Flow sampler (disabled for now - would need flow checkpoint)
    use_flow = config.get("use_flow", False)

    num_rounds = config.get("num_rounds", 3)
    tasks_per_round = config.get("tasks_per_round", 10)

    all_tasks = []
    all_executions = []

    for round_id in range(1, num_rounds + 1):
        print(f"\n=== Round {round_id} ===")

        for i in range(tasks_per_round):
            # Get tool menu if using tools
            tool_menu = None
            if use_tools:
                from flowcurriculum_r0.tools.api_definitions import get_tool_menu
                tool_menu = get_tool_menu(config.get("domain", "restaurant"))

            # Generate task
            task = generator.generate_task(
                domain=config.get("domain", "restaurant"),
                tool_menu=tool_menu,
            )

            # Solve
            execution = solver.solve_task(task["prompt"], tools=tool_menu)

            # Verify
            verification = verifier.verify_execution(task, execution, api_simulator)

            # Record
            task_record = TaskRecord(
                task_id=task["task_id"],
                round_id=round_id,
                query=task["prompt"],
                tool_menu=[],
                gold_calls=[],
                spec=TaskSpec(
                    domain=task.get("domain", "unknown"),
                    source="baseline",
                ),
                source="baseline",
            )

            execution_record = TaskExecutionRecord(
                task_id=task["task_id"],
                round_id=round_id,
                solver_id="llm_solver",
                success=execution["success"],
                reward=verification.get("reward", 1.0 if verification["accepted"] else 0.0),
                error_type=ErrorType(verification.get("error_type", "none")) if verification.get("error_type") else ErrorType.NONE,
                steps=len(execution.get("steps", [])),
            )

            buffer.append_tasks([task_record])
            buffer.append_executions([execution_record])

            all_tasks.append(task_record.to_dict())
            all_executions.append(execution_record.to_dict())

            status = "✓" if verification["accepted"] else "✗"
            print(f"  Task {i+1}: {status} {task['prompt'][:50]}...")

        # GRPO training after each round
        if round_id > 1:  # Need at least 2 rounds for comparison
            print(f"\n  Training Solver with GRPO...")
            train_metrics = grpo_trainer.train(
                all_tasks,
                all_executions,
                root / "runs" / "grpo_checkpoints",
            )
            print(f"  GRPO: loss={train_metrics.get('loss', 0):.3f}")

    # Summary
    total_tasks = len(all_tasks)
    accepted_tasks = sum(1 for ex in all_executions if ex["reward"] >= 1.0)
    acceptance_rate = accepted_tasks / total_tasks if total_tasks > 0 else 0.0

    return {
        "rounds": num_rounds,
        "total_tasks": total_tasks,
        "accepted_tasks": accepted_tasks,
        "acceptance_rate": acceptance_rate,
        "use_flow": use_flow,
    }
