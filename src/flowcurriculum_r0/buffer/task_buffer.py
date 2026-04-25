from __future__ import annotations

from collections import Counter, defaultdict
from pathlib import Path
from shutil import rmtree

from flowcurriculum_r0.buffer.jsonl_store import JsonlStore
from flowcurriculum_r0.schemas import (
    DifficultyFeatureRecord,
    DifficultyLabelRecord,
    ErrorType,
    FlowTrainingRecord,
    LatentPairRecord,
    TaskBlueprint,
    TaskExecutionRecord,
    TaskRecord,
)


class TaskBuffer:
    def __init__(self, root: str | Path):
        self.root = Path(root)
        self.tasks = JsonlStore(self.root / "tasks.jsonl", TaskRecord.from_dict)
        self.executions = JsonlStore(
            self.root / "executions.jsonl", TaskExecutionRecord.from_dict
        )
        self.blueprints = JsonlStore(self.root / "blueprints.jsonl", TaskBlueprint.from_dict)
        self.difficulty_features = JsonlStore(
            self.root / "difficulty_features.jsonl", DifficultyFeatureRecord.from_dict
        )
        self.difficulty_labels = JsonlStore(
            self.root / "difficulty_labels.jsonl", DifficultyLabelRecord.from_dict
        )
        self.latent_pairs = JsonlStore(
            self.root / "latent_pairs.jsonl", LatentPairRecord.from_dict
        )
        self.flow_training_records = JsonlStore(
            self.root / "flow_training_records.jsonl", FlowTrainingRecord.from_dict
        )

    def clear(self) -> None:
        if self.root.exists():
            rmtree(self.root)

    def append_tasks(self, tasks: list[TaskRecord]) -> None:
        self.tasks.append(tasks)

    def append_executions(self, executions: list[TaskExecutionRecord]) -> None:
        self.executions.append(executions)

    def append_blueprints(self, blueprints: list[TaskBlueprint]) -> None:
        self.blueprints.append(blueprints)

    def append_difficulty_features(self, features: list[DifficultyFeatureRecord]) -> None:
        self.difficulty_features.append(features)

    def append_difficulty_labels(self, labels: list[DifficultyLabelRecord]) -> None:
        self.difficulty_labels.append(labels)

    def replace_difficulty_features(self, features: list[DifficultyFeatureRecord]) -> None:
        self.difficulty_features.replace(features)

    def replace_difficulty_labels(self, labels: list[DifficultyLabelRecord]) -> None:
        self.difficulty_labels.replace(labels)

    def replace_latent_pairs(self, pairs: list[LatentPairRecord]) -> None:
        self.latent_pairs.replace(pairs)

    def replace_flow_training_records(self, records: list[FlowTrainingRecord]) -> None:
        self.flow_training_records.replace(records)

    def load_tasks(
        self,
        round_id: int | None = None,
        domain: str | None = None,
        source: str | None = None,
    ) -> list[TaskRecord]:
        tasks = self.tasks.load()
        return [
            task
            for task in tasks
            if (round_id is None or task.round_id == round_id)
            and (domain is None or task.spec.domain == domain)
            and (source is None or task.source == source or task.spec.source == source)
        ]

    def load_executions(
        self,
        round_id: int | None = None,
        success: bool | None = None,
        error_type: ErrorType | str | None = None,
    ) -> list[TaskExecutionRecord]:
        executions = self.executions.load()
        normalized_error_type = (
            ErrorType(error_type) if isinstance(error_type, str) else error_type
        )
        return [
            execution
            for execution in executions
            if (round_id is None or execution.round_id == round_id)
            and (success is None or execution.success == success)
            and (
                normalized_error_type is None
                or execution.error_type == normalized_error_type
            )
        ]

    def load_blueprints(
        self, round_id: int | None = None, domain: str | None = None
    ) -> list[TaskBlueprint]:
        blueprints = self.blueprints.load()
        return [
            blueprint
            for blueprint in blueprints
            if (round_id is None or blueprint.round_id == round_id)
            and (domain is None or blueprint.domain == domain)
        ]

    def load_difficulty_features(
        self, round_id: int | None = None, domain: str | None = None
    ) -> list[DifficultyFeatureRecord]:
        features = self.difficulty_features.load()
        return [
            feature
            for feature in features
            if (round_id is None or feature.round_id == round_id)
            and (domain is None or feature.domain == domain)
        ]

    def load_difficulty_labels(
        self, round_id: int | None = None, domain: str | None = None
    ) -> list[DifficultyLabelRecord]:
        labels = self.difficulty_labels.load()
        return [
            label
            for label in labels
            if (round_id is None or label.round_id == round_id)
            and (domain is None or label.domain == domain)
        ]

    def load_latent_pairs(
        self, round_id: int | None = None, pairing_type: str | None = None
    ) -> list[LatentPairRecord]:
        pairs = self.latent_pairs.load()
        return [
            pair
            for pair in pairs
            if (round_id is None or pair.round_id == round_id)
            and (pairing_type is None or pair.pairing_type == pairing_type)
        ]

    def load_flow_training_records(self, round_id: int | None = None) -> list[FlowTrainingRecord]:
        records = self.flow_training_records.load()
        return [
            record
            for record in records
            if round_id is None or record.round_id == round_id
        ]

    def load_accepted_tasks(self, round_id: int | None = None) -> list[TaskRecord]:
        successful_ids = {
            execution.task_id
            for execution in self.load_executions(round_id=round_id, success=True)
        }
        return [task for task in self.load_tasks(round_id=round_id) if task.task_id in successful_ids]

    def load_rejected_tasks(self, round_id: int | None = None) -> list[TaskRecord]:
        failed_ids = {
            execution.task_id
            for execution in self.load_executions(round_id=round_id, success=False)
        }
        return [task for task in self.load_tasks(round_id=round_id) if task.task_id in failed_ids]

    def summary(self) -> dict:
        tasks = self.load_tasks()
        executions = self.load_executions()
        blueprints = self.load_blueprints()
        task_rounds = Counter(task.round_id for task in tasks)
        domain_counts = Counter(task.spec.domain for task in tasks)
        error_counts = Counter(execution.error_type.value for execution in executions)
        success_by_round: dict[int, list[bool]] = defaultdict(list)
        for execution in executions:
            success_by_round[execution.round_id].append(execution.success)
        accuracy_by_round = {
            str(round_id): sum(values) / len(values)
            for round_id, values in sorted(success_by_round.items())
            if values
        }
        return {
            "tasks": len(tasks),
            "executions": len(executions),
            "blueprints": len(blueprints),
            "rounds": dict(sorted(task_rounds.items())),
            "domains": dict(sorted(domain_counts.items())),
            "errors": dict(sorted(error_counts.items())),
            "accuracy_by_round": accuracy_by_round,
            "accepted_tasks": len(self.load_accepted_tasks()),
            "rejected_tasks": len(self.load_rejected_tasks()),
            "difficulty_features": len(self.load_difficulty_features()),
            "difficulty_labels": len(self.load_difficulty_labels()),
            "latent_pairs": len(self.load_latent_pairs()),
            "flow_training_records": len(self.load_flow_training_records()),
        }
