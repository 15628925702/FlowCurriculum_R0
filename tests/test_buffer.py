from flowcurriculum_r0.baseline import run_baseline_round
from flowcurriculum_r0.blueprint import extract_blueprint
from flowcurriculum_r0.buffer import TaskBuffer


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
