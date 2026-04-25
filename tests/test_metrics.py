from flowcurriculum_r0.baseline import run_baseline_round
from flowcurriculum_r0.blueprint import extract_blueprint
from flowcurriculum_r0.metrics import coverage_entropy, frontier_alignment


def test_curriculum_metrics_return_expected_ranges() -> None:
    tasks, _ = run_baseline_round(round_id=1, task_count=6)
    blueprints = [extract_blueprint(task) for task in tasks]

    assert frontier_alignment([0.1, 0.6, 0.7], threshold=0.5) == 2 / 3
    assert coverage_entropy(blueprints) > 0
