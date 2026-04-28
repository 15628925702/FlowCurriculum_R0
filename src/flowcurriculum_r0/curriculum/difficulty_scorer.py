"""Richer difficulty feedback scorer g_φ: predicts learning value U_t(τ; h_t)."""
import torch
import torch.nn as nn
from typing import Dict, Any, List


class DifficultyScorer(nn.Module):
    """Predicts learning value U_t(τ; h_t) for curriculum selection."""

    def __init__(self, latent_dim: int = 128, state_dim: int = 64, hidden_dim: int = 256):
        super().__init__()
        self.latent_dim = latent_dim
        self.state_dim = state_dim

        # MLP scorer: g_φ(τ; h_t) = MLP_φ(feat(τ, h_t))
        self.scorer = nn.Sequential(
            nn.Linear(latent_dim + state_dim, hidden_dim),
            nn.ReLU(),
            nn.Linear(hidden_dim, hidden_dim),
            nn.ReLU(),
            nn.Linear(hidden_dim, 1)
        )

    def forward(self, z: torch.Tensor, h_t: torch.Tensor) -> torch.Tensor:
        """
        Predict learning value.

        Args:
            z: Blueprint latent [batch, latent_dim]
            h_t: Solver state summary [batch, state_dim]

        Returns:
            Learning value scores [batch, 1]
        """
        if z.dim() == 1:
            z = z.unsqueeze(0)
        if h_t.dim() == 1:
            h_t = h_t.unsqueeze(0)

        # Expand h_t to match batch size if needed
        if h_t.size(0) == 1 and z.size(0) > 1:
            h_t = h_t.expand(z.size(0), -1)

        features = torch.cat([z, h_t], dim=-1)
        learned_score = self.scorer(features)
        heuristic_score = self._heuristic_prior(z, h_t)
        return 0.5 * learned_score + 0.5 * heuristic_score

    def compute_learning_gain(
        self,
        task_results: List[Dict[str, Any]],
        bucket_key: str = "domain"
    ) -> Dict[str, float]:
        """
        Compute delayed learning gain: y_t(τ) = ΔAcc - α·ΔInvalid + β·ΔSemanticFix.

        Args:
            task_results: List of task execution results with bucket info
            bucket_key: Key to group tasks by (e.g., "domain", "call_depth")

        Returns:
            Dict mapping task_id to learning gain
        """
        # Group by bucket
        buckets = {}
        for result in task_results:
            bucket = result.get(bucket_key, "default")
            if bucket not in buckets:
                buckets[bucket] = []
            buckets[bucket].append(result)

        # Compute per-bucket metrics
        learning_gains = {}
        for task in task_results:
            task_id = task.get("task_id")
            bucket = task.get(bucket_key, "default")
            bucket_tasks = buckets[bucket]

            # Compute bucket-level changes (simplified)
            acc_gain = sum(1 for t in bucket_tasks if t.get("reward", 0) >= 1.0) / len(bucket_tasks)
            invalid_rate = sum(1 for t in bucket_tasks if t.get("error_type") == "invalid") / len(bucket_tasks)
            semantic_fix = sum(1 for t in bucket_tasks if t.get("repaired", False)) / len(bucket_tasks)

            # y_t(τ) = ΔAcc - α·ΔInvalid + β·ΔSemanticFix
            alpha, beta = 0.5, 0.3
            learning_gain = acc_gain - alpha * invalid_rate + beta * semantic_fix
            learning_gains[task_id] = learning_gain

        return learning_gains

    def pairwise_ranking_loss(
        self,
        z_i: torch.Tensor,
        z_j: torch.Tensor,
        h_t: torch.Tensor,
        y_i: float,
        y_j: float,
        margin: float = 0.1
    ) -> torch.Tensor:
        """
        Pairwise ranking loss: if y_i > y_j, then g_φ(τ_i; h_t) > g_φ(τ_j; h_t).

        Args:
            z_i, z_j: Blueprint latents for tasks i and j
            h_t: Solver state summary
            y_i, y_j: Learning gain labels
            margin: Margin for ranking loss

        Returns:
            Ranking loss
        """
        score_i = self.forward(z_i, h_t)
        score_j = self.forward(z_j, h_t)

        if y_i > y_j:
            # score_i should be > score_j
            loss = torch.relu(margin - (score_i - score_j))
        elif y_j > y_i:
            # score_j should be > score_i
            loss = torch.relu(margin - (score_j - score_i))
        else:
            # Equal, no loss
            loss = torch.tensor(0.0)

        return loss

    def _heuristic_prior(self, z: torch.Tensor, h_t: torch.Tensor) -> torch.Tensor:
        """A deterministic prior that stabilizes early frontier construction."""
        # Blueprint encoder is deterministic: dimensions 0..13 are structural features,
        # 14/15 are hashed categorical terms, and later dimensions are zero padded.
        menu_size = z[:, 0:1]
        call_depth = z[:, 2:3]
        dependency_density = z[:, 3:4]
        lexical_specificity = z[:, 8:9]
        repairability = z[:, 13:14]
        solver_success = h_t[:, 0:1]
        # Prefer tasks that are somewhat complex but still repairable; as solver gets
        # stronger, frontier should shift toward higher-complexity tasks.
        return (
            0.20 * menu_size
            + 0.35 * call_depth
            + 0.25 * dependency_density
            + 0.10 * lexical_specificity
            + 0.25 * repairability
            - 0.20 * solver_success
        )
