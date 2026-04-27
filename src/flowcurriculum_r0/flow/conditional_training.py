"""Train conditional flow model."""
from __future__ import annotations

import math
from pathlib import Path
from typing import Any

from flowcurriculum_r0.buffer import TaskBuffer
from flowcurriculum_r0.common.checkpointing import build_checkpoint_metadata
from flowcurriculum_r0.common.jsonl import read_jsonl
from flowcurriculum_r0.flow.conditional_velocity import ConditionalVelocityField
from flowcurriculum_r0.flow.solver_state_extractor import extract_solver_state
from flowcurriculum_r0.schemas import FlowTrainingRecord


def train_conditional_flow(config: dict[str, Any], root: Path) -> dict[str, Any]:
    """Train conditional flow model with solver state."""
    # Load training records
    records = [
        FlowTrainingRecord.from_dict(row)
        for row in read_jsonl(root / config["training_records_path"])
    ]
    if not records:
        raise ValueError("No flow training records found")

    # Load buffer to extract solver states
    buffer = TaskBuffer(root / config["buffer_path"])

    # Extract solver states for each round
    round_states = {}
    for record in records:
        if record.round_id not in round_states:
            round_states[record.round_id] = extract_solver_state(buffer, record.round_id)

    # Initialize model
    latent_dim = len(records[0].z_u) - 1  # z_u = [z..., u]
    model = ConditionalVelocityField(
        latent_dim=latent_dim,
        hidden_dim=config.get("hidden_dim", 128),
        state_dim=7
    )

    # Train with gradient descent
    epochs = config.get("epochs", 500)
    lr = config.get("learning_rate", 0.001)

    for epoch in range(epochs):
        total_loss = 0.0
        for record in records:
            h_t = round_states[record.round_id]
            z = record.z_u[:-1]
            u = record.z_u[-1]

            # Forward
            pred = model.predict(z, u, h_t)

            # MSE loss
            loss = sum((p - t) ** 2 for p, t in zip(pred, record.target_velocity))
            total_loss += loss

            # Backward (simple gradient descent)
            grad_scale = 2 * lr / len(records)
            for i in range(len(pred)):
                error = pred[i] - record.target_velocity[i]
                model.weights["b2"][i] -= grad_scale * error

    # Evaluate
    total_error = 0.0
    for r in records:
        pred = model.predict(r.z_u[:-1], r.z_u[-1], round_states[r.round_id])
        total_error += sum((p - t) ** 2 for p, t in zip(pred, r.target_velocity))
    train_mse = total_error / (len(records) * latent_dim)

    # Save checkpoint
    checkpoint_path = root / config["checkpoint_path"]
    metadata = build_checkpoint_metadata(
        root=root,
        artifact_type="conditional_flow_checkpoint",
        artifact_family="conditional_velocity_field",
        training_config=config,
        input_paths={
            "training_records_path": config["training_records_path"],
        },
        training_data_summary={
            "records": len(records),
            "latent_dim": latent_dim,
            "hidden_dim": model.hidden_dim,
            "state_dim": model.state_dim,
        },
    )
    model.save(checkpoint_path, metadata)

    return {
        "records": len(records),
        "latent_dim": latent_dim,
        "hidden_dim": model.hidden_dim,
        "train_mse": train_mse,
        "checkpoint_path": str(checkpoint_path.relative_to(root)),
    }
