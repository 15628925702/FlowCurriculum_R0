from flowcurriculum_r0.baseline import run_baseline_round
from flowcurriculum_r0.blueprint import extract_blueprint
from flowcurriculum_r0.scorer import build_delayed_gain_labels, build_difficulty_features
from flowcurriculum_r0.trainer import build_solver_state_summary


def test_build_difficulty_features_from_round_records() -> None:
    tasks, executions = run_baseline_round(round_id=1, task_count=6)
    blueprints = [extract_blueprint(task) for task in tasks]
    state = build_solver_state_summary(1, tasks, executions)

    features = build_difficulty_features(blueprints, executions, state)

    assert len(features) == 6
    assert features[0].task_id == blueprints[0].task_id
    assert 0.0 <= features[0].prediction_entropy <= 1.0
    assert features[0].error_type in {"none", "grounding"}


def test_build_delayed_gain_labels_between_rounds() -> None:
    current_tasks, current_executions = run_baseline_round(round_id=1, task_count=9)
    next_tasks, next_executions = run_baseline_round(round_id=2, task_count=9)

    labels = build_delayed_gain_labels(
        current_tasks,
        current_executions,
        next_tasks,
        next_executions,
    )

    assert len(labels) == 9
    calendar_labels = [label for label in labels if label.domain == "calendar"]
    assert calendar_labels
    assert calendar_labels[0].bucket_gain > 0.0
