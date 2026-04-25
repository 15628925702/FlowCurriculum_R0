from flowcurriculum_r0.baseline import run_baseline_round
from flowcurriculum_r0.blueprint import extract_blueprint
from flowcurriculum_r0.buffer import TaskBuffer
from flowcurriculum_r0.scorer import build_difficulty_features
from flowcurriculum_r0.trainer import build_solver_state_summary


def test_task_buffer_round_trip(tmp_path) -> None:
    tasks, executions = run_baseline_round(round_id=1, task_count=2)
    blueprints = [extract_blueprint(task) for task in tasks]
    buffer = TaskBuffer(tmp_path)

    buffer.append_tasks(tasks)
    buffer.append_executions(executions)
    buffer.append_blueprints(blueprints)

    assert len(buffer.load_tasks()) == 2
    assert len(buffer.load_executions(round_id=1)) == 2
    assert len(buffer.load_blueprints(round_id=1)) == 2


def test_task_buffer_queries_and_summary(tmp_path) -> None:
    tasks, executions = run_baseline_round(round_id=1, task_count=6)
    buffer = TaskBuffer(tmp_path)
    buffer.append_tasks(tasks)
    buffer.append_executions(executions)
    buffer.append_blueprints([extract_blueprint(task) for task in tasks])

    assert len(buffer.load_tasks(domain="travel")) == 2
    assert len(buffer.load_executions(error_type="grounding")) == 3
    assert len(buffer.load_accepted_tasks()) == 3
    assert len(buffer.load_rejected_tasks()) == 3

    summary = buffer.summary()
    assert summary["tasks"] == 6
    assert summary["accepted_tasks"] == 3
    assert summary["rejected_tasks"] == 3


def test_task_buffer_replaces_difficulty_features(tmp_path) -> None:
    tasks, executions = run_baseline_round(round_id=1, task_count=3)
    blueprints = [extract_blueprint(task) for task in tasks]
    state = build_solver_state_summary(1, tasks, executions)
    features = build_difficulty_features(blueprints, executions, state)
    buffer = TaskBuffer(tmp_path)

    buffer.replace_difficulty_features(features)
    buffer.replace_difficulty_features(features[:1])

    assert len(buffer.load_difficulty_features()) == 1


def test_task_buffer_replaces_latent_pairs(tmp_path) -> None:
    from flowcurriculum_r0.schemas import LatentPairRecord

    buffer = TaskBuffer(tmp_path)
    pair = LatentPairRecord(
        pair_id="pair-1",
        round_id=1,
        source_task_id="s",
        frontier_task_id="f",
        source_score=0.1,
        frontier_score=0.9,
        cost=1.0,
        pairing_type="nearest",
        z0=[0.0, 1.0],
        z1=[1.0, 0.0],
    )

    buffer.replace_latent_pairs([pair])
    buffer.replace_latent_pairs([])

    assert buffer.load_latent_pairs() == []
