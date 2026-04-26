from flowcurriculum_r0.flow import (
    LinearVelocityField,
    build_flow_training_records,
    flow_mse,
    sample_flow_guided_blueprints,
    trajectory_diagnostics,
)
from flowcurriculum_r0.schemas import LatentPairRecord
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
    predictions = model.predict_many(records)
    checkpoint = tmp_path / "flow.json"
    model.save(checkpoint)
    loaded = LinearVelocityField.load(checkpoint)

    assert flow_mse(records, predictions) >= 0.0
    assert loaded.predict(records[0]) == model.predict(records[0])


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
    )
    diagnostics = trajectory_diagnostics([(source_blueprint, 0.2)], samples)

    assert len(samples) == 2
    assert samples[0].round_id == 5
    assert diagnostics["mean_guidance_shift"] >= 0.0


def _pair() -> LatentPairRecord:
    return LatentPairRecord(
        pair_id="pair-1",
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
) -> TaskBlueprint:
    return TaskBlueprint(
        task_id=task_id,
        round_id=1,
        domain="travel",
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
