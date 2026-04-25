from flowcurriculum_r0.flow import LinearVelocityField, build_flow_training_records, flow_mse
from flowcurriculum_r0.schemas import LatentPairRecord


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
