"""Flow-guided curriculum sampler."""
from __future__ import annotations

from copy import deepcopy
from typing import Any, Dict, Optional

import torch

from .blueprint_encoder import BlueprintEncoder
from .difficulty_scorer import DifficultyScorer
from .flow_model import ConditionalFlowModel
from .pool_manager import CurriculumPoolManager


class FlowCurriculumSampler:
    """
    Flow-guided curriculum sampler.

    Samples frontier blueprint latents z̃ ~ v_θ(· | h_t) for task generation.
    """

    def __init__(
        self,
        encoder: BlueprintEncoder,
        scorer: DifficultyScorer,
        flow_model: ConditionalFlowModel,
        pool_manager: CurriculumPoolManager
    ):
        self.encoder = encoder
        self.scorer = scorer
        self.flow_model = flow_model
        self.pool_manager = pool_manager
        self.reference_blueprints: list[dict[str, Any]] = []
        self.reference_latents: torch.Tensor | None = None

    def set_reference_blueprints(
        self,
        blueprints: list[dict[str, Any]],
        latents: Optional[torch.Tensor] = None,
    ) -> None:
        self.reference_blueprints = [deepcopy(blueprint) for blueprint in blueprints]
        if latents is None:
            encoded = [self.encoder.encode(blueprint) for blueprint in self.reference_blueprints]
            self.reference_latents = torch.tensor(encoded, dtype=torch.float32)
        else:
            self.reference_latents = latents.detach().cpu()

    def sample_frontier_latent(
        self,
        h_t: torch.Tensor,
        source_latents: Optional[torch.Tensor] = None,
        num_steps: int = 10,
        target_time: float = 1.0,
    ) -> torch.Tensor:
        """
        Sample frontier blueprint latent z̃ ~ v_θ(· | h_t).

        Args:
            h_t: Solver state summary [state_dim]
            source_latents: Optional source latents to start from [N, latent_dim]
            num_steps: Number of flow integration steps
            target_time: Integration horizon in [0, 1]

        Returns:
            Sampled frontier latent [latent_dim]
        """
        if source_latents is None or source_latents.size(0) == 0:
            # Sample random starting point
            z_0 = torch.randn(1, self.encoder.latent_dim)
        else:
            # Sample from source pool
            idx = torch.randint(0, source_latents.size(0), (1,))
            z_0 = source_latents[idx]

        # Integrate flow from source to frontier
        z_1 = self.flow_model.sample_trajectory(
            z_0,
            h_t.unsqueeze(0),
            num_steps=num_steps,
            target_time=target_time,
        )

        return z_1.squeeze(0)

    def latent_to_blueprint(self, z: torch.Tensor) -> Dict[str, Any]:
        """
        Convert latent z back to blueprint (approximate inverse of encoder).

        This is a simplified version - in practice, you might want to:
        1. Train a decoder network
        2. Use nearest-neighbor lookup in a blueprint database
        3. Use control tokens/soft prompts directly

        Args:
            z: Blueprint latent [latent_dim]

        Returns:
            Blueprint dictionary
        """
        if self.reference_blueprints and self.reference_latents is not None and self.reference_latents.numel() > 0:
            query = z.detach().cpu().unsqueeze(0)
            distances = torch.cdist(query, self.reference_latents, p=2).squeeze(0)
            index = int(torch.argmin(distances).item())
            blueprint = deepcopy(self.reference_blueprints[index])
        else:
            blueprint = {
                "domain": "restaurant",
                "context_type": "medium",
                "menu_size": 5,
                "gold_calls": [],
                "call_depth": 2,
                "dependency_density": 0.5,
                "parameter_graph_width": 2,
                "cross_tool_coupling": 0.3,
                "query_length": 80,
                "constraint_count": 2,
                "lexical_specificity": 0.6,
                "ambiguity_score": 0.2,
                "grounding_score": 0.8,
                "parser_robustness": 0.85,
                "semantic_fragility": 0.4,
                "repairability": 0.7,
            }

        blueprint["latent"] = z.detach().cpu().numpy().tolist()
        return blueprint

    def sample_blueprint(
        self,
        h_t: torch.Tensor,
        source_latents: Optional[torch.Tensor] = None,
        target_time: float = 1.0,
        num_steps: int = 10,
    ) -> Dict[str, Any]:
        """
        Sample a frontier blueprint for task generation.

        Args:
            h_t: Solver state summary
            source_latents: Optional source latents
            target_time: Integration horizon in [0, 1]
            num_steps: Number of flow integration steps

        Returns:
            Blueprint dictionary
        """
        z = self.sample_frontier_latent(
            h_t,
            source_latents,
            num_steps=num_steps,
            target_time=target_time,
        )
        return self.latent_to_blueprint(z)
