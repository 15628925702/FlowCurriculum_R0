from flowcurriculum_r0.baseline import run_baseline_round
from flowcurriculum_r0.blueprint import extract_blueprint
from flowcurriculum_r0.flow import build_frontier_pool, build_source_pool, sample_frontier_blueprints
from flowcurriculum_r0.scorer import score_blueprint
from flowcurriculum_r0.trainer import build_solver_state_summary


def test_scaffold_curriculum_pipeline_samples_frontier_blueprints() -> None:
    tasks, executions = run_baseline_round(round_id=1, task_count=9)
    blueprints = [extract_blueprint(task) for task in tasks]
    state = build_solver_state_summary(1, tasks, executions)
    scored = [(blueprint, score_blueprint(blueprint, state)) for blueprint in blueprints]

    source_pool = build_source_pool(scored)
    frontier_pool = build_frontier_pool(scored)
    samples = sample_frontier_blueprints(frontier_pool, count=3, round_id=2)

    assert source_pool
    assert frontier_pool
    assert len(samples) == 3
    assert all(sample.round_id == 2 for sample in samples)
