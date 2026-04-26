from __future__ import annotations

from pathlib import Path
from typing import Any

from flowcurriculum_r0.buffer import TaskBuffer
from flowcurriculum_r0.common.jsonl import append_jsonl
from flowcurriculum_r0.scorer.feature_builder import build_difficulty_features
from flowcurriculum_r0.scorer.label_builder import build_delayed_gain_labels
from flowcurriculum_r0.trainer import build_solver_state_summary


def export_scorer_data(config: dict[str, Any], root: Path) -> dict[str, Any]:
    buffer = TaskBuffer(root / config["buffer_dir"])
    rounds = sorted({task.round_id for task in buffer.load_tasks()})
    if not rounds:
        raise ValueError("No tasks found. Run baseline first.")

    all_features = []
    all_labels = []
    for round_id in rounds:
        tasks = buffer.load_tasks(round_id=round_id)
        executions = buffer.load_executions(round_id=round_id)
        blueprints = buffer.load_blueprints(round_id=round_id)
        state = build_solver_state_summary(round_id, tasks, executions)
        all_features.extend(build_difficulty_features(blueprints, executions, state))

        next_round = round_id + 1
        if next_round in rounds:
            all_labels.extend(
                build_delayed_gain_labels(
                    tasks,
                    executions,
                    buffer.load_tasks(round_id=next_round),
                    buffer.load_executions(round_id=next_round),
                )
            )

    buffer.replace_difficulty_features(all_features)
    buffer.replace_difficulty_labels(all_labels)

    output_dir = root / "runs" / str(config.get("run_name", "smoke"))
    output_dir.mkdir(parents=True, exist_ok=True)
    features_path = output_dir / "difficulty_features.jsonl"
    labels_path = output_dir / "difficulty_labels.jsonl"
    features_path.unlink(missing_ok=True)
    labels_path.unlink(missing_ok=True)
    append_jsonl(features_path, [feature.to_dict() for feature in all_features])
    append_jsonl(labels_path, [label.to_dict() for label in all_labels])

    return {
        "rounds": rounds,
        "features": len(all_features),
        "labels": len(all_labels),
        "features_path": str(features_path.relative_to(root)),
        "labels_path": str(labels_path.relative_to(root)),
    }
