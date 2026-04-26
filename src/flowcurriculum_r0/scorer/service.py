from __future__ import annotations

import json
from pathlib import Path

from flowcurriculum_r0.schemas import (
    DifficultyFeatureRecord,
    SolverStateSummary,
    TaskBlueprint,
)
from flowcurriculum_r0.scorer.heuristic import score_blueprint
from flowcurriculum_r0.scorer.linear_model import LinearDifficultyScorer
from flowcurriculum_r0.scorer.mlp_model import MLPDifficultyScorer


class ScorerService:
    def score(self, blueprint: TaskBlueprint, state: SolverStateSummary) -> float:
        raise NotImplementedError

    def score_many(
        self, blueprints: list[TaskBlueprint], state: SolverStateSummary
    ) -> list[tuple[TaskBlueprint, float]]:
        return [(blueprint, self.score(blueprint, state)) for blueprint in blueprints]


class HeuristicScorerService(ScorerService):
    def score(self, blueprint: TaskBlueprint, state: SolverStateSummary) -> float:
        return score_blueprint(blueprint, state)


class LearnedScorerService(ScorerService):
    def __init__(self, checkpoint_path: str | Path):
        checkpoint_data = json.loads(Path(checkpoint_path).read_text(encoding="utf-8"))
        model_type = checkpoint_data.get("model_type", "linear_difficulty_scorer")
        if model_type == "linear_difficulty_scorer":
            self.model = LinearDifficultyScorer.load(checkpoint_path)
        elif model_type == "mlp_difficulty_scorer":
            self.model = MLPDifficultyScorer.load(checkpoint_path)
        else:
            raise ValueError(f"Unsupported model type: {model_type}")

    def score(self, blueprint: TaskBlueprint, state: SolverStateSummary) -> float:
        feature = DifficultyFeatureRecord(
            task_id=blueprint.task_id,
            round_id=blueprint.round_id,
            domain=blueprint.domain,
            pass_k=0.0,
            prediction_entropy=0.0,
            self_consistency=0.0,
            semantic_judge_score=max(
                0.0, min(1.0, blueprint.repairability - blueprint.semantic_fragility)
            ),
            error_type="unknown",
            novelty_score=state.coverage_gaps.get(blueprint.domain, 0.5),
            repairability=blueprint.repairability,
            risk_score=min(
                1.0, blueprint.semantic_fragility + (1.0 - blueprint.parser_robustness)
            ),
            query_length=blueprint.query_length,
            call_depth=blueprint.call_depth,
            dependency_density=blueprint.dependency_density,
            solver_domain_accuracy=state.bucket_accuracy.get(
                blueprint.domain, state.overall_accuracy
            ),
            solver_overall_accuracy=state.overall_accuracy,
        )
        return self.model.predict(feature)


def make_scorer_service(config: dict, root: Path) -> ScorerService:
    scorer_type = str(config.get("scorer_type", "heuristic"))
    if scorer_type == "heuristic":
        return HeuristicScorerService()
    if scorer_type == "learned":
        checkpoint = config.get("scorer_checkpoint")
        if not checkpoint:
            raise ValueError("scorer_checkpoint is required when scorer_type=learned")
        return LearnedScorerService(root / str(checkpoint))
    raise ValueError(f"Unsupported scorer_type: {scorer_type}")
