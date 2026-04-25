from flowcurriculum_r0.baseline import run_baseline_round
from flowcurriculum_r0.blueprint import extract_blueprint
from flowcurriculum_r0.scorer import (
    HeuristicScorerService,
    LearnedScorerService,
    LinearDifficultyScorer,
    build_delayed_gain_labels,
    build_difficulty_features,
)
from flowcurriculum_r0.trainer import build_solver_state_summary


def test_heuristic_scorer_service_scores_many() -> None:
    tasks, executions = run_baseline_round(round_id=1, task_count=3)
    blueprints = [extract_blueprint(task) for task in tasks]
    state = build_solver_state_summary(1, tasks, executions)
    service = HeuristicScorerService()

    scored = service.score_many(blueprints, state)

    assert len(scored) == 3
    assert all(isinstance(score, float) for _, score in scored)


def test_learned_scorer_service_loads_checkpoint(tmp_path) -> None:
    round1_tasks, round1_execs = run_baseline_round(round_id=1, task_count=9)
    round2_tasks, round2_execs = run_baseline_round(round_id=2, task_count=9)
    blueprints = [extract_blueprint(task) for task in round1_tasks]
    state = build_solver_state_summary(1, round1_tasks, round1_execs)
    features = build_difficulty_features(blueprints, round1_execs, state)
    labels = build_delayed_gain_labels(round1_tasks, round1_execs, round2_tasks, round2_execs)
    scorer = LinearDifficultyScorer.fit(features, labels, epochs=5, learning_rate=0.01)
    checkpoint = tmp_path / "scorer.json"
    scorer.save(checkpoint)

    service = LearnedScorerService(checkpoint)
    score = service.score(blueprints[0], state)

    assert isinstance(score, float)
