from flowcurriculum_r0.baseline import run_baseline_round
from flowcurriculum_r0.blueprint import extract_blueprint
from flowcurriculum_r0.scorer import (
    LinearDifficultyScorer,
    build_delayed_gain_labels,
    build_difficulty_features,
    evaluate_predictions,
    split_features_and_labels_by_round,
)
from flowcurriculum_r0.trainer import build_solver_state_summary


def test_linear_scorer_trains_predicts_and_round_trips(tmp_path) -> None:
    round1_tasks, round1_execs = run_baseline_round(round_id=1, task_count=9)
    round2_tasks, round2_execs = run_baseline_round(round_id=2, task_count=9)
    blueprints = [extract_blueprint(task) for task in round1_tasks]
    state = build_solver_state_summary(1, round1_tasks, round1_execs)
    features = build_difficulty_features(blueprints, round1_execs, state)
    labels = build_delayed_gain_labels(round1_tasks, round1_execs, round2_tasks, round2_execs)

    scorer = LinearDifficultyScorer.fit(features, labels, epochs=10, learning_rate=0.01)
    scorer.checkpoint_metadata = {
        "artifact_type": "scorer_checkpoint",
        "run_name": "unit",
        "training_config_hash": "abc123",
    }
    predictions = scorer.predict_many(features)
    checkpoint = tmp_path / "scorer.json"
    scorer.save(checkpoint)
    loaded = LinearDifficultyScorer.load(checkpoint)

    assert len(predictions) == len(features)
    assert loaded.predict(features[0]) == scorer.predict(features[0])
    assert loaded.checkpoint_metadata == scorer.checkpoint_metadata


def test_scorer_split_and_eval_metrics_include_bucket_gain() -> None:
    round1_tasks, round1_execs = run_baseline_round(round_id=1, task_count=9)
    round2_tasks, round2_execs = run_baseline_round(round_id=2, task_count=9)
    round3_tasks, round3_execs = run_baseline_round(round_id=3, task_count=9)
    round1_blueprints = [extract_blueprint(task) for task in round1_tasks]
    round2_blueprints = [extract_blueprint(task) for task in round2_tasks]
    round1_state = build_solver_state_summary(1, round1_tasks, round1_execs)
    round2_state = build_solver_state_summary(2, round2_tasks, round2_execs)
    features = build_difficulty_features(round1_blueprints, round1_execs, round1_state)
    features.extend(build_difficulty_features(round2_blueprints, round2_execs, round2_state))
    labels = build_delayed_gain_labels(round1_tasks, round1_execs, round2_tasks, round2_execs)
    labels.extend(build_delayed_gain_labels(round2_tasks, round2_execs, round3_tasks, round3_execs))

    train_features, train_labels, eval_features, eval_labels = split_features_and_labels_by_round(
        features, labels, eval_round=2
    )
    scorer = LinearDifficultyScorer.fit(train_features, train_labels, epochs=5, learning_rate=0.01)
    metrics = evaluate_predictions(eval_features, eval_labels, scorer.predict_many(eval_features))

    assert len(train_features) == 9
    assert len(eval_features) == 9
    assert "bucket_gain_correlation" in metrics
