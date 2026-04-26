from flowcurriculum_r0.baseline import BaselineGenerationConfig, run_baseline_round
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


def test_baseline_generation_config_expands_task_diversity() -> None:
    config = BaselineGenerationConfig(
        domains=("travel", "finance", "calendar", "shopping"),
        tool_names=("search", "calculate", "lookup", "filter", "rank"),
        menu_size=5,
        max_call_depth=3,
        multi_call_every=2,
        constraint_density=1.5,
        ambiguity_every=3,
        variant_count=3,
    )

    tasks, executions = run_baseline_round(
        round_id=1,
        task_count=8,
        generation_config=config,
    )
    blueprints = [extract_blueprint(task) for task in tasks]

    assert len({task.spec.domain for task in tasks}) == 4
    assert {len(task.tool_menu) for task in tasks} == {5}
    assert max(len(task.gold_calls) for task in tasks) == 3
    assert max(blueprint.constraint_count for blueprint in blueprints) >= 1
    assert any(blueprint.ambiguity_indicator == 1.0 for blueprint in blueprints)
    assert any(not execution.success for execution in executions)


def test_frontier_replay_can_round_robin_domains() -> None:
    tasks, _ = run_baseline_round(
        round_id=3,
        task_count=6,
        generation_config={"domains": ["travel", "finance", "calendar"]},
    )
    blueprints = [extract_blueprint(task) for task in tasks]
    frontier_pool = [(blueprint, 1.0) for blueprint in blueprints]

    samples = sample_frontier_blueprints(
        frontier_pool,
        count=3,
        round_id=4,
        diversify_by="domain",
    )

    assert {sample.domain for sample in samples} == {"calendar", "finance", "travel"}
