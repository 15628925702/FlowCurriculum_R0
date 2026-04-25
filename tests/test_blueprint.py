from flowcurriculum_r0.baseline import run_baseline_round
from flowcurriculum_r0.blueprint import BlueprintEncoder, extract_blueprint


def test_extract_blueprint_has_expected_core_fields() -> None:
    tasks, _ = run_baseline_round(round_id=1, task_count=1)
    blueprint = extract_blueprint(tasks[0])

    assert blueprint.task_id == tasks[0].task_id
    assert blueprint.menu_size == 3
    assert blueprint.gold_call_count == 2
    assert blueprint.call_depth == 2
    assert blueprint.parser_robustness == 1.0


def test_blueprint_encoder_returns_fixed_dimension() -> None:
    tasks, _ = run_baseline_round(round_id=1, task_count=1)
    blueprint = extract_blueprint(tasks[0])
    encoder = BlueprintEncoder(latent_dim=16)

    vector = encoder.encode(blueprint)

    assert len(vector) == 16
    assert all(isinstance(item, float) for item in vector)
