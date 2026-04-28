"""Source/Frontier pool construction and OT-based task pairing."""
import torch
import numpy as np
from typing import List, Tuple, Dict, Any
from scipy.optimize import linear_sum_assignment


class CurriculumPoolManager:
    """
    Manages source and frontier pools for curriculum learning.

    - Source pool D_t^src: Low learning value but verified stable tasks
    - Frontier pool D_t^fr: High learning value at competence frontier
    """

    def __init__(
        self,
        source_threshold: float = 0.3,
        frontier_threshold: float = 0.6,
        max_pool_size: int = 1000
    ):
        self.source_threshold = source_threshold
        self.frontier_threshold = frontier_threshold
        self.max_pool_size = max_pool_size

    def build_pools(
        self,
        tasks: List[Dict[str, Any]],
        latents: torch.Tensor,
        scores: torch.Tensor
    ) -> Tuple[torch.Tensor, torch.Tensor, List[int], List[int]]:
        """
        Build source and frontier pools from scored tasks.

        Args:
            tasks: List of task dictionaries
            latents: Blueprint latents [N, latent_dim]
            scores: Learning value scores [N, 1] or [N]

        Returns:
            (source_latents, frontier_latents, source_indices, frontier_indices)
        """
        if scores.dim() == 2:
            scores = scores.squeeze(-1)

        if len(scores) == 0:
            return (
                torch.empty(0, latents.size(1)),
                torch.empty(0, latents.size(1)),
                [],
                [],
            )

        score_values = scores.detach().cpu()
        source_quantile_value = torch.quantile(score_values, 0.35).item()
        frontier_quantile_value = torch.quantile(score_values, 0.65).item()

        # Source pool: low value but stable (verified)
        source_mask = (scores <= source_quantile_value) & \
                      torch.tensor([t.get("verified", False) for t in tasks])
        source_indices = torch.where(source_mask)[0].tolist()

        # Frontier pool: high value at competence frontier
        frontier_mask = scores >= frontier_quantile_value
        frontier_indices = torch.where(frontier_mask)[0].tolist()

        # Limit pool sizes
        if len(source_indices) > self.max_pool_size:
            source_indices = np.random.choice(
                source_indices, self.max_pool_size, replace=False
            ).tolist()
        if len(frontier_indices) > self.max_pool_size:
            frontier_indices = np.random.choice(
                frontier_indices, self.max_pool_size, replace=False
            ).tolist()

        source_latents = latents[source_indices] if source_indices else torch.empty(0, latents.size(1))
        frontier_latents = latents[frontier_indices] if frontier_indices else torch.empty(0, latents.size(1))

        return source_latents, frontier_latents, source_indices, frontier_indices

    def ot_pairing(
        self,
        source_latents: torch.Tensor,
        frontier_latents: torch.Tensor,
        method: str = "hungarian"
    ) -> List[Tuple[int, int]]:
        """
        Optimal transport pairing between source and frontier.

        Args:
            source_latents: Source pool latents [N_src, latent_dim]
            frontier_latents: Frontier pool latents [N_fr, latent_dim]
            method: "hungarian" for exact OT, "nearest" for nearest-neighbor

        Returns:
            List of (source_idx, frontier_idx) pairs
        """
        if source_latents.size(0) == 0 or frontier_latents.size(0) == 0:
            return []

        if method == "nearest":
            return self._nearest_neighbor_pairing(source_latents, frontier_latents)
        elif method == "hungarian":
            return self._hungarian_pairing(source_latents, frontier_latents)
        else:
            raise ValueError(f"Unknown pairing method: {method}")

    def _nearest_neighbor_pairing(
        self,
        source_latents: torch.Tensor,
        frontier_latents: torch.Tensor
    ) -> List[Tuple[int, int]]:
        """Nearest-neighbor pairing (fast but suboptimal)."""
        pairs = []
        for i in range(source_latents.size(0)):
            # Find nearest frontier point
            distances = torch.norm(frontier_latents - source_latents[i], dim=1)
            j = torch.argmin(distances).item()
            pairs.append((i, j))
        return pairs

    def _hungarian_pairing(
        self,
        source_latents: torch.Tensor,
        frontier_latents: torch.Tensor
    ) -> List[Tuple[int, int]]:
        """Hungarian algorithm for optimal transport (exact but slower)."""
        # Compute cost matrix (L2 distances)
        cost_matrix = torch.cdist(source_latents, frontier_latents, p=2).cpu().numpy()

        # Handle unequal sizes by padding
        n_src, n_fr = cost_matrix.shape
        if n_src > n_fr:
            # More sources than frontiers: pad frontier side
            cost_matrix = np.pad(
                cost_matrix,
                ((0, 0), (0, n_src - n_fr)),
                constant_values=1e6
            )
        elif n_fr > n_src:
            # More frontiers than sources: pad source side
            cost_matrix = np.pad(
                cost_matrix,
                ((0, n_fr - n_src), (0, 0)),
                constant_values=1e6
            )

        # Solve assignment problem
        row_ind, col_ind = linear_sum_assignment(cost_matrix)

        # Filter out padded pairs
        pairs = [
            (i, j) for i, j in zip(row_ind, col_ind)
            if i < n_src and j < n_fr
        ]

        return pairs

    def bucket_pairing(
        self,
        tasks: List[Dict[str, Any]],
        source_indices: List[int],
        frontier_indices: List[int],
        bucket_key: str = "domain"
    ) -> List[Tuple[int, int]]:
        """
        Bucket-wise pairing: match source and frontier within same bucket.

        Args:
            tasks: List of task dictionaries
            source_indices: Indices of source tasks
            frontier_indices: Indices of frontier tasks
            bucket_key: Key to group by (e.g., "domain", "call_depth")

        Returns:
            List of (source_idx, frontier_idx) pairs
        """
        # Group by bucket
        source_buckets = {}
        frontier_buckets = {}

        for idx in source_indices:
            bucket = tasks[idx].get(bucket_key, "default")
            if bucket not in source_buckets:
                source_buckets[bucket] = []
            source_buckets[bucket].append(idx)

        for idx in frontier_indices:
            bucket = tasks[idx].get(bucket_key, "default")
            if bucket not in frontier_buckets:
                frontier_buckets[bucket] = []
            frontier_buckets[bucket].append(idx)

        # Pair within each bucket
        pairs = []
        for bucket in source_buckets:
            if bucket not in frontier_buckets:
                continue

            src_list = source_buckets[bucket]
            fr_list = frontier_buckets[bucket]

            # Simple round-robin pairing
            for i, src_idx in enumerate(src_list):
                fr_idx = fr_list[i % len(fr_list)]
                pairs.append((src_idx, fr_idx))

        return pairs
