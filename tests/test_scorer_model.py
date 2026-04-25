from flowcurriculum_r0.baseline import run_baseline_round
from flowcurriculum_r0.blueprint import extract_blueprint
from flowcurriculum_r0.scorer import LinearDifficultyScorer, build_delayed_gain_labels, build_difficulty_features
from flowcurriculum_r0.trainer import build_solver_state_summary


def test_linear_scorer_trains_predicts_and_round_trips(tmp_path) -> None:
    round1_tasks, round1_execs = run_baseline_round(round_id=1, task_count=9)
    round2_tasks, round2_execs = run_baseline_round(round_id=2, task_count=9)
    blueprints = [extract_blueprint(task) for task in round1_tasks]
    state = build_solver_state_summary(1, round1_tasks, round1_execs)
    features = build_difficulty_features(blueprints, round1_execs, state)
    labels = build_delayed_gain_labels(round1_tasks, round1_execs, round2_tasks, round2_execs)

    scorer = LinearDifficultyScorer.fit(features, labels, epochs=10, learning_rate=0.01)
    predictions = scorer.predict_many(features)
    checkpoint = tmp_path / "scorer.json"
    scorer.save(checkpoint)
    loaded = LinearDifficultyScorer.load(checkpoint)

    assert len(predictions) == len(features)
    assert loaded.predict(features[0]) == scorer.predict(features[0])
