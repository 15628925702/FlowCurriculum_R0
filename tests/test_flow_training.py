from flowcurriculum_r0.flow import (
    LinearVelocityField,
    build_flow_training_records,
    build_flow_trajectory_records,
    flow_diagnostics,
    flow_mse,
    integrate_flow_guided_latent,
    sample_flow_guided_blueprints,
    split_flow_records_by_pair,
    trajectory_diagnostics,
)
from flowcurriculum_r0.schemas import FlowTrajectoryRecord, LatentPairRecord
from flowcurriculum_r0.schemas.blueprint import TaskBlueprint


def test_build_flow_training_records_from_latent_pairs() -> None:
    pair = _pair()

    records = build_flow_training_records([pair], steps_per_pair=3)

    assert len(records) == 3
    assert records[0].u == 0.25
    assert records[0].z_u == [0.25, 0.5]
    assert records[0].target_velocity == [1.0, 0.0]


def test_linear_velocity_field_trains_and_predicts(tmp_path) -> None:
    records = build_flow_training_records([_pair()], steps_per_pair=3)

    model = LinearVelocityField.fit(records, epochs=10, learning_rate=0.01)
    model.checkpoint_metadata = {
        "artifact_type": "flow_checkpoint",
        "run_name": "unit",
        "training_config_hash": "def456",
    }
    predictions = model.predict_many(records)
    checkpoint = tmp_path / "flow.json"
    model.save(checkpoint)
    loaded = LinearVelocityField.load(checkpoint)

    assert flow_mse(records, predictions) >= 0.0
    assert loaded.predict(records[0]) == model.predict(records[0])
    assert loaded.checkpoint_metadata == model.checkpoint_metadata


def test_flow_guided_sampler_returns_frontier_matched_blueprints() -> None:
    pair = _pair_16d()
    records = build_flow_training_records([pair], steps_per_pair=3)
    model = LinearVelocityField.fit(records, epochs=10, learning_rate=0.01)
    source_blueprint = _blueprint("source", 1, 1, 0.1, 0.9)
    frontier_blueprint = _blueprint("frontier", 2, 2, 0.2, 0.8)

    samples = sample_flow_guided_blueprints(
        source_pool=[(source_blueprint, 0.2)],
        frontier_pool=[(frontier_blueprint, 0.8)],
        velocity_field=model,
        count=2,
        round_id=5,
        integration_steps=3,
    )
    diagnostics = trajectory_diagnostics([(source_blueprint, 0.2)], samples)
    path = integrate_flow_guided_latent(
        source_blueprint,
        model,
        step_size=0.5,
        integration_steps=3,
    )

    assert len(samples) == 2
    assert samples[0].round_id == 5
    assert len(path) == 4
    assert len(path[-1]) == model.output_dim
    assert diagnostics["mean_guidance_shift"] >= 0.0


def test_flow_guided_sampler_can_round_robin_domains() -> None:
    pair = _pair_16d()
    records = build_flow_training_records([pair], steps_per_pair=3)
    model = LinearVelocityField.fit(records, epochs=10, learning_rate=0.01)
    source_blueprint = _blueprint("source", 1, 1, 0.1, 0.9)
    frontier_pool = [
        (_blueprint("frontier-a", 2, 2, 0.2, 0.8, domain="calendar"), 0.8),
        (_blueprint("frontier-b", 2, 2, 0.2, 0.8, domain="finance"), 0.8),
        (_blueprint("frontier-c", 2, 2, 0.2, 0.8, domain="research"), 0.8),
    ]

    samples = sample_flow_guided_blueprints(
        source_pool=[(source_blueprint, 0.2)],
        frontier_pool=frontier_pool,
        velocity_field=model,
        count=3,
        round_id=5,
        integration_steps=3,
        diversify_by="domain",
    )

    assert {sample.domain for sample in samples} == {"calendar", "finance", "research"}


def test_flow_guided_integration_rejects_non_positive_steps() -> None:
    records = build_flow_training_records([_pair_16d()], steps_per_pair=3)
    model = LinearVelocityField.fit(records, epochs=10, learning_rate=0.01)

    try:
        integrate_flow_guided_latent(
            _blueprint("source", 1, 1, 0.1, 0.9),
            model,
            integration_steps=0,
        )
    except ValueError as exc:
        assert "integration_steps" in str(exc)
    else:
        raise AssertionError("Expected integration_steps validation error")


def test_flow_split_diagnostics_and_trajectory_records_round_trip() -> None:
    records = build_flow_training_records([_pair("a"), _pair("b")], steps_per_pair=3)
    train_records, eval_records = split_flow_records_by_pair(records, eval_pair_fraction=0.5)
    model = LinearVelocityField.fit(train_records, epochs=10, learning_rate=0.01)
    metrics = flow_diagnostics(eval_records, model.predict_many(eval_records))
    trajectory_records = build_flow_trajectory_records(eval_records, model, split="eval")
    restored = FlowTrajectoryRecord.from_dict(trajectory_records[0].to_dict())

    assert len(train_records) == 3
    assert len(eval_records) == 3
    assert metrics["count"] == 3.0
    assert "mean_smoothness" in metrics
    assert len(trajectory_records) == len(eval_records)
    assert restored.split == "eval"
    assert restored.velocity_norm >= 0.0


def _pair(pair_id: str = "pair-1") -> LatentPairRecord:
    return LatentPairRecord(
        pair_id=f"pair-{pair_id}",
        round_id=1,
        source_task_id="s",
        frontier_task_id="f",
        source_score=0.1,
        frontier_score=0.9,
        cost=1.0,
        pairing_type="nearest",
        z0=[0.0, 0.5],
        z1=[1.0, 0.5],
    )


def _pair_16d() -> LatentPairRecord:
    z0 = [0.0 for _ in range(16)]
    z1 = [0.0 for _ in range(16)]
    z1[0] = 1.0
    return LatentPairRecord(
        pair_id="pair-16d",
        round_id=1,
        source_task_id="s",
        frontier_task_id="f",
        source_score=0.1,
        frontier_score=0.9,
        cost=1.0,
        pairing_type="nearest",
        z0=z0,
        z1=z1,
    )


def _blueprint(
    task_id: str,
    menu_size: int,
    call_depth: int,
    fragility: float,
    repairability: float,
    domain: str = "travel",
) -> TaskBlueprint:
    return TaskBlueprint(
        task_id=task_id,
        round_id=1,
        domain=domain,
        context_type="synthetic",
        menu_size=menu_size,
        gold_call_count=call_depth,
        call_depth=call_depth,
        dependency_density=0.1,
        cross_tool_coupling=0.2,
        parameter_graph_width=1,
        query_length=10,
        constraint_count=1,
        lexical_specificity=0.8,
        ambiguity_indicator=0.0,
        grounding_score=1.0,
        parser_robustness=1.0,
        semantic_fragility=fragility,
        repairability=repairability,
    )
