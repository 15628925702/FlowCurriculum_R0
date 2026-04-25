from flowcurriculum_r0.baseline import run_baseline_round
from flowcurriculum_r0.trainer import build_solver_state_summary


def test_solver_state_summary_tracks_round_accuracy_and_errors() -> None:
    tasks, executions = run_baseline_round(round_id=1, task_count=6)
    state = build_solver_state_summary(1, tasks, executions)

    assert state.round_id == 1
    assert state.overall_accuracy == 3 / 6
    assert state.bucket_accuracy["calendar"] == 0.0
    assert state.error_histogram["grounding"] == 3
    assert "2" in state.tool_depth_weakness
