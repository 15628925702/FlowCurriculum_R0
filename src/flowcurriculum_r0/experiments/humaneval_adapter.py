"""HumanEval benchmark adapter for FlowCurriculum-R0."""
from __future__ import annotations

from typing import Any


def load_humaneval_tasks(max_tasks: int = 100) -> list[dict[str, Any]]:
    """Load HumanEval tasks.

    Args:
        max_tasks: Maximum number of tasks to load

    Returns:
        List of HumanEval tasks
    """
    try:
        from datasets import load_dataset
    except ImportError:
        raise ImportError("Please install datasets: pip install datasets")

    dataset = load_dataset("openai_humaneval", split="test")
    tasks = []

    for i, item in enumerate(dataset):
        if i >= max_tasks:
            break

        tasks.append({
            "task_id": item["task_id"],
            "prompt": item["prompt"],
            "test": item["test"],
            "entry_point": item["entry_point"],
            "canonical_solution": item["canonical_solution"],
        })

    return tasks


def verify_humaneval_solution(
    task: dict[str, Any],
    execution: dict[str, Any],
) -> dict[str, Any]:
    """Verify HumanEval solution.

    Args:
        task: HumanEval task with test cases
        execution: Execution result with code output

    Returns:
        Verification result
    """
    code = execution.get("output", "")

    if not code:
        return {
            "accepted": False,
            "feedback": "No code generated",
            "error_type": "empty_output",
            "reward": 0.0,
        }

    try:
        # Execute code and tests
        exec_globals = {}
        exec(code + "\n" + task["test"], exec_globals)

        return {
            "accepted": True,
            "feedback": "All tests passed",
            "error_type": None,
            "reward": 1.0,
        }
    except AssertionError as e:
        return {
            "accepted": False,
            "feedback": f"Test failed: {str(e)}",
            "error_type": "test_failed",
            "reward": 0.0,
        }
    except Exception as e:
        return {
            "accepted": False,
            "feedback": f"Execution error: {str(e)}",
            "error_type": "execution_error",
            "reward": 0.0,
        }


def convert_to_flowcurriculum_format(
    humaneval_tasks: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """Convert HumanEval tasks to FlowCurriculum format.

    Args:
        humaneval_tasks: List of HumanEval tasks

    Returns:
        List of tasks in FlowCurriculum format
    """
    tasks = []

    for ht in humaneval_tasks:
        task = {
            "task_id": ht["task_id"],
            "query": ht["prompt"],
            "spec": {
                "domain": "code_generation",
                "context_type": "humaneval",
                "source": "humaneval",
                "metadata": {
                    "entry_point": ht["entry_point"],
                    "test": ht["test"],
                }
            },
            "round_id": 1,
            "source": "humaneval",
            "gold_calls": [],
            "tool_menu": [],
        }
        tasks.append(task)

    return tasks
