from flowcurriculum_r0.baseline import run_baseline_round
from flowcurriculum_r0.blueprint import BlueprintEncoder, extract_blueprint
from flowcurriculum_r0.flow import build_frontier_pool, build_source_pool, nearest_pairing
from flowcurriculum_r0.scorer import score_blueprint
from flowcurriculum_r0.trainer import build_solver_state_summary


def test_nearest_pairing_creates_latent_pair_records() -> None:
    tasks, executions = run_baseline_round(round_id=3, task_count=9)
    blueprints = [extract_blueprint(task) for task in tasks]
    state = build_solver_state_summary(3, tasks, executions)
    scored = [(blueprint, score_blueprint(blueprint, state)) for blueprint in blueprints]
    source_pool = build_source_pool(scored)
    frontier_pool = build_frontier_pool(scored)
    encoder = BlueprintEncoder(latent_dim=16)

    pairs = nearest_pairing(source_pool, frontier_pool, encoder, round_id=3)

    assert pairs
    assert pairs[0].pairing_type == "nearest"
    assert len(pairs[0].z0) == 16
    assert len(pairs[0].z1) == 16
    assert pairs[0].cost >= 0.0
