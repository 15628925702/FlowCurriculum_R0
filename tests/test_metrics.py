from flowcurriculum_r0.baseline import run_baseline_round
from flowcurriculum_r0.blueprint import extract_blueprint
from flowcurriculum_r0.metrics import (
    coverage_entropy,
    frontier_alignment,
    sampler_comparison_explanation,
)


def test_curriculum_metrics_return_expected_ranges() -> None:
    tasks, _ = run_baseline_round(round_id=1, task_count=6)
    blueprints = [extract_blueprint(task) for task in tasks]

    assert frontier_alignment([0.1, 0.6, 0.7], threshold=0.5) == 2 / 3
    assert coverage_entropy(blueprints) > 0


def test_sampler_comparison_explanation_reports_distribution_deltas() -> None:
    frontier_summary = {
        "sample_task_ids": ["a", "b"],
        "frontier_alignment": 0.5,
        "coverage_entropy": 0.0,
        "trajectory": {"mean_guidance_shift": 1.0},
        "domain_distribution": {"travel": 2},
        "call_depth_distribution": {"1": 2},
        "menu_size_distribution": {"3": 2},
    }
    flow_summary = {
        "sample_task_ids": ["b", "c"],
        "frontier_alignment": 1.0,
        "coverage_entropy": 0.7,
        "trajectory": {"mean_guidance_shift": 3.0},
        "domain_distribution": {"finance": 1, "travel": 1},
        "call_depth_distribution": {"1": 1, "3": 1},
        "menu_size_distribution": {"5": 2},
    }

    explanation = sampler_comparison_explanation(frontier_summary, flow_summary)

    assert explanation["sample_id_overlap"] == 1
    assert explanation["frontier_alignment_delta"] == 0.5
    assert explanation["domain_distribution_delta"]["finance"] == 1
    assert explanation["primary_difference"] == "domain_mix"
