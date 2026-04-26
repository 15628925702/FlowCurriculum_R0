#!/usr/bin/env python
"""Execute verbalized prompts with synthetic solver."""
from __future__ import annotations

import json
import sys
from pathlib import Path

from flowcurriculum_r0.baseline.loop import _solve_task, BaselineGenerationConfig
from flowcurriculum_r0.schemas import TaskRecord, TaskSpec, ToolSpec


def main() -> None:
    if len(sys.argv) < 2:
        print("Usage: execute_verbalized_prompts.py <prompts.jsonl>")
        sys.exit(1)

    prompts_path = Path(sys.argv[1])
    output_path = prompts_path.parent / "executions.jsonl"

    config = BaselineGenerationConfig()

    with prompts_path.open() as f:
        prompts = [json.loads(line) for line in f]

    executions = []
    for prompt_data in prompts:
        task = _prompt_to_task(prompt_data)
        execution = _solve_task(task, config)
        executions.append(
            {
                "task_id": execution.task_id,
                "round_id": execution.round_id,
                "success": execution.success,
                "error_type": execution.error_type.value if execution.error_type else None,
                "prompt": prompt_data["prompt"],
            }
        )

    with output_path.open("w") as f:
        for execution in executions:
            f.write(json.dumps(execution) + "\n")

    success_count = sum(1 for ex in executions if ex["success"])
    print(f"Executed {len(executions)} prompts: {success_count} succeeded, {len(executions) - success_count} failed")
    print(f"Results written to {output_path}")


def _prompt_to_task(prompt_data: dict) -> TaskRecord:
    metadata = prompt_data["metadata"]
    domain = metadata["domain"]
    menu_size = metadata["menu_size"]

    tool_names = ["search", "calculate", "lookup", "filter", "rank", "summarize"][:menu_size]
    menu = [_tool_spec(name) for name in tool_names]

    return TaskRecord(
        task_id=prompt_data["task_id"],
        round_id=prompt_data["round_id"],
        query=prompt_data["prompt"],
        tool_menu=menu,
        gold_calls=[],
        spec=TaskSpec(domain=domain, context_type="verbalized", source="flow_guided"),
    )


def _tool_spec(name: str) -> ToolSpec:
    parameters = {
        "search": {"query": "string"},
        "calculate": {"expr": "string"},
        "lookup": {"key": "string"},
        "filter": {"field": "string", "value": "string"},
        "rank": {"key": "string", "limit": "integer"},
        "summarize": {"document": "string"},
    }
    descriptions = {
        "search": "Search for facts",
        "calculate": "Compute numeric results",
        "lookup": "Lookup structured records",
        "filter": "Filter records by a field",
        "rank": "Rank candidate records",
        "summarize": "Summarize a retrieved record",
    }
    return ToolSpec(
        name=name,
        description=descriptions.get(name, f"Use the {name} tool"),
        parameters=parameters.get(name, {"input": "string"}),
    )


if __name__ == "__main__":
    main()
