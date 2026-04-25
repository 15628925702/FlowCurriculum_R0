from __future__ import annotations

from pathlib import Path

from flowcurriculum_r0.buffer.jsonl_store import JsonlStore
from flowcurriculum_r0.schemas import TaskBlueprint, TaskExecutionRecord, TaskRecord


class TaskBuffer:
    def __init__(self, root: str | Path):
        self.root = Path(root)
        self.tasks = JsonlStore(self.root / "tasks.jsonl", TaskRecord.from_dict)
        self.executions = JsonlStore(
            self.root / "executions.jsonl", TaskExecutionRecord.from_dict
        )
        self.blueprints = JsonlStore(self.root / "blueprints.jsonl", TaskBlueprint.from_dict)

    def append_tasks(self, tasks: list[TaskRecord]) -> None:
        self.tasks.append(tasks)

    def append_executions(self, executions: list[TaskExecutionRecord]) -> None:
        self.executions.append(executions)

    def append_blueprints(self, blueprints: list[TaskBlueprint]) -> None:
        self.blueprints.append(blueprints)

    def load_tasks(self, round_id: int | None = None) -> list[TaskRecord]:
        tasks = self.tasks.load()
        if round_id is None:
            return tasks
        return [task for task in tasks if task.round_id == round_id]

    def load_executions(self, round_id: int | None = None) -> list[TaskExecutionRecord]:
        executions = self.executions.load()
        if round_id is None:
            return executions
        return [execution for execution in executions if execution.round_id == round_id]

    def load_blueprints(self, round_id: int | None = None) -> list[TaskBlueprint]:
        blueprints = self.blueprints.load()
        if round_id is None:
            return blueprints
        return [blueprint for blueprint in blueprints if blueprint.round_id == round_id]
