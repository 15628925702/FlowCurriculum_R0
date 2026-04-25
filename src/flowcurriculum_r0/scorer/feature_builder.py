from __future__ import annotations

import math

from flowcurriculum_r0.schemas import (
    DifficultyFeatureRecord,
    ErrorType,
    SolverStateSummary,
    TaskBlueprint,
    TaskExecutionRecord,
)


def build_difficulty_features(
    blueprints: list[TaskBlueprint],
    executions: list[TaskExecutionRecord],
    state: SolverStateSummary,
) -> list[DifficultyFeatureRecord]:
    execution_by_task = {execution.task_id: execution for execution in executions}
    return [
        _build_feature(blueprint, execution_by_task.get(blueprint.task_id), state)
        for blueprint in blueprints
    ]


def _build_feature(
    blueprint: TaskBlueprint,
    execution: TaskExecutionRecord | None,
    state: SolverStateSummary,
) -> DifficultyFeatureRecord:
    success = bool(execution.success) if execution else False
    error_type = execution.error_type.value if execution else ErrorType.INVALID.value
    pass_k = 1.0 if success else 0.0
    domain_accuracy = state.bucket_accuracy.get(blueprint.domain, state.overall_accuracy)
    prediction_entropy = _binary_entropy(domain_accuracy)
    self_consistency = 1.0 - prediction_entropy
    semantic_judge_score = _semantic_judge_proxy(blueprint, execution)
    novelty_score = state.coverage_gaps.get(blueprint.domain, 0.5)
    risk_score = min(1.0, blueprint.semantic_fragility + (1.0 - blueprint.parser_robustness))

    return DifficultyFeatureRecord(
        task_id=blueprint.task_id,
        round_id=blueprint.round_id,
        domain=blueprint.domain,
        pass_k=pass_k,
        prediction_entropy=prediction_entropy,
        self_consistency=self_consistency,
        semantic_judge_score=semantic_judge_score,
        error_type=error_type,
        novelty_score=novelty_score,
        repairability=blueprint.repairability,
        risk_score=risk_score,
        query_length=blueprint.query_length,
        call_depth=blueprint.call_depth,
        dependency_density=blueprint.dependency_density,
        solver_domain_accuracy=domain_accuracy,
        solver_overall_accuracy=state.overall_accuracy,
    )


def _binary_entropy(probability: float) -> float:
    p = min(max(probability, 1e-9), 1.0 - 1e-9)
    entropy = -(p * math.log2(p) + (1.0 - p) * math.log2(1.0 - p))
    return max(0.0, min(1.0, entropy))


def _semantic_judge_proxy(
    blueprint: TaskBlueprint, execution: TaskExecutionRecord | None
) -> float:
    if execution and execution.success:
        return 1.0
    if blueprint.parser_robustness <= 0:
        return 0.0
    return max(0.0, min(1.0, blueprint.repairability - blueprint.semantic_fragility))
