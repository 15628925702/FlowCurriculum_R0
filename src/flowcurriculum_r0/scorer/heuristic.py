from __future__ import annotations

from flowcurriculum_r0.schemas import SolverStateSummary, TaskBlueprint


def score_blueprint(blueprint: TaskBlueprint, state: SolverStateSummary) -> float:
    """First-version learning-value proxy.

    This is deliberately simple and deterministic. It gives the pipeline a stable
    scoring contract before learned scorer training is implemented.
    """

    uncertainty_value = 1.0 - abs(_domain_accuracy(blueprint, state) - 0.5) * 2.0
    repair_value = blueprint.repairability
    novelty_value = state.coverage_gaps.get(blueprint.domain, 0.5)
    risk = min(1.0, blueprint.semantic_fragility + (1.0 - blueprint.parser_robustness))
    score = 0.4 * uncertainty_value + 0.25 * repair_value + 0.25 * novelty_value - 0.2 * risk
    return max(0.0, min(1.0, score))


def _domain_accuracy(blueprint: TaskBlueprint, state: SolverStateSummary) -> float:
    return state.bucket_accuracy.get(blueprint.domain, state.overall_accuracy)
