from __future__ import annotations

from pathlib import Path
from typing import Any

from flowcurriculum_r0.common.checkpointing import build_checkpoint_metadata
from flowcurriculum_r0.common.jsonl import read_jsonl
from flowcurriculum_r0.flow.diagnostics import flow_diagnostics, split_flow_records_by_pair
from flowcurriculum_r0.flow.linear_velocity import LinearVelocityField
from flowcurriculum_r0.schemas import FlowTrainingRecord


def train_linear_flow(config: dict[str, Any], root: Path) -> dict[str, Any]:
    records = [
        FlowTrainingRecord.from_dict(row)
        for row in read_jsonl(root / config["training_records_path"])
    ]
    if not records:
        raise ValueError("No flow training records found. Run export_flow_training_data first.")

    train_records, eval_records = split_flow_records_by_pair(
        records,
        eval_pair_fraction=float(config.get("eval_pair_fraction", 0.34)),
    )

    model = LinearVelocityField.fit(
        train_records,
        epochs=int(config.get("epochs", 300)),
        learning_rate=float(config.get("learning_rate", 0.01)),
        l2=float(config.get("l2", 0.0001)),
    )
    train_metrics = flow_diagnostics(train_records, model.predict_many(train_records))
    eval_metrics = flow_diagnostics(eval_records, model.predict_many(eval_records))
    all_metrics = flow_diagnostics(records, model.predict_many(records))

    checkpoint_path = root / config["checkpoint_path"]
    model.checkpoint_metadata = build_checkpoint_metadata(
        root=root,
        artifact_type="flow_checkpoint",
        artifact_family="linear_velocity_field",
        training_config=config,
        input_paths={
            "training_records_path": config["training_records_path"],
        },
        training_data_summary={
            "records": len(records),
            "train_records": len(train_records),
            "eval_records": len(eval_records),
            "steps_per_pair": config.get("steps_per_pair"),
            "eval_pair_fraction": float(config.get("eval_pair_fraction", 0.34)),
            "input_dim": model.input_dim,
            "output_dim": model.output_dim,
        },
    )
    model.save(checkpoint_path)
    return {
        "records": len(records),
        "train_records": len(train_records),
        "eval_records": len(eval_records),
        "input_dim": model.input_dim,
        "output_dim": model.output_dim,
        "mse": all_metrics["mse"],
        "train_metrics": train_metrics,
        "eval_metrics": eval_metrics,
        "all_metrics": all_metrics,
        "checkpoint_path": str(checkpoint_path.relative_to(root)),
        "checkpoint_metadata": model.checkpoint_metadata,
    }
