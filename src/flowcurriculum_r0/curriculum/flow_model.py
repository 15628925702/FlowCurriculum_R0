"""Frontier-conditioned flow model v_θ: learns source→frontier distribution transport."""
import torch
import torch.nn as nn
import math
from typing import Tuple


class ConditionalFlowModel(nn.Module):
    """
    Frontier-conditioned flow matching model.

    Learns velocity field v_θ(z, u, h_t) for conditional flow matching.
    Training objective: L_FM(θ) = E[||v_θ(z_u, u, h_t) - ż_u||²]
    """

    def __init__(self, latent_dim: int = 128, state_dim: int = 64, hidden_dim: int = 256):
        super().__init__()
        self.latent_dim = latent_dim
        self.state_dim = state_dim

        # Time embedding dimension
        self.time_embed_dim = 64

        # Sinusoidal time embedding
        self.time_embed = SinusoidalTimeEmbedding(self.time_embed_dim)

        # Velocity network: v_θ(z, u, h_t) = MLP_θ([z, γ(u), P·h_t])
        input_dim = latent_dim + self.time_embed_dim + state_dim
        self.velocity_net = nn.Sequential(
            nn.Linear(input_dim, hidden_dim),
            nn.ReLU(),
            nn.Linear(hidden_dim, hidden_dim),
            nn.ReLU(),
            nn.Linear(hidden_dim, hidden_dim),
            nn.ReLU(),
            nn.Linear(hidden_dim, latent_dim)
        )

    def forward(self, z: torch.Tensor, u: torch.Tensor, h_t: torch.Tensor) -> torch.Tensor:
        """
        Compute velocity field v_θ(z, u, h_t).

        Args:
            z: Current position in latent space [batch, latent_dim]
            u: Flow time ∈ [0, 1] [batch, 1] or [batch]
            h_t: Solver state summary [batch, state_dim]

        Returns:
            Velocity [batch, latent_dim]
        """
        if z.dim() == 1:
            z = z.unsqueeze(0)
        if u.dim() == 0:
            u = u.unsqueeze(0).unsqueeze(0)
        elif u.dim() == 1:
            u = u.unsqueeze(1)
        if h_t.dim() == 1:
            h_t = h_t.unsqueeze(0)

        # Expand h_t to match batch size if needed
        if h_t.size(0) == 1 and z.size(0) > 1:
            h_t = h_t.expand(z.size(0), -1)

        # Time embedding
        time_emb = self.time_embed(u.squeeze(-1))

        # Concatenate [z, γ(u), h_t]
        features = torch.cat([z, time_emb, h_t], dim=-1)

        return self.velocity_net(features)

    def sample_trajectory(
        self,
        z_0: torch.Tensor,
        h_t: torch.Tensor,
        num_steps: int = 10,
        target_time: float = 1.0,
    ) -> torch.Tensor:
        """
        Sample from flow by integrating from z_0 to z_1.

        Args:
            z_0: Starting point (source) [batch, latent_dim]
            h_t: Solver state summary [batch, state_dim]
            num_steps: Number of integration steps
            target_time: Integration horizon in [0, 1]

        Returns:
            Final point z_1 (frontier) [batch, latent_dim]
        """
        target_time = max(0.0, min(1.0, float(target_time)))
        if target_time == 0.0:
            return z_0

        z = z_0
        num_steps = max(1, num_steps)
        dt = target_time / num_steps

        for step in range(num_steps):
            u = torch.tensor([step * dt], device=z.device)
            velocity = self.forward(z, u, h_t)
            z = z + velocity * dt

        return z

    def compute_cfm_loss(
        self,
        z_0: torch.Tensor,
        z_1: torch.Tensor,
        h_t: torch.Tensor,
        sigma: float = 0.01
    ) -> torch.Tensor:
        """
        Compute conditional flow matching loss.

        L_FM(θ) = E[||v_θ(z_u, u, h_t) - ż_u||²]

        where z_u = (1-u)z_0 + u·z_1 + σ(u)·ε

        Args:
            z_0: Source latents [batch, latent_dim]
            z_1: Frontier latents [batch, latent_dim]
            h_t: Solver state summary [batch, state_dim]
            sigma: Noise scale

        Returns:
            CFM loss
        """
        batch_size = z_0.size(0)

        # Sample random time u ∈ [0, 1]
        u = torch.rand(batch_size, 1, device=z_0.device)

        # Sample noise ε ~ N(0, I)
        epsilon = torch.randn_like(z_0) * sigma

        # Interpolation path: z_u = (1-u)z_0 + u·z_1 + σ(u)·ε
        z_u = (1 - u) * z_0 + u * z_1 + epsilon

        # True velocity: ż_u = z_1 - z_0 (for linear interpolation)
        z_dot = z_1 - z_0

        # Predicted velocity
        v_pred = self.forward(z_u, u, h_t)

        # MSE loss
        loss = torch.mean((v_pred - z_dot) ** 2)

        return loss


class SinusoidalTimeEmbedding(nn.Module):
    """Sinusoidal time embedding γ(u)."""

    def __init__(self, embed_dim: int):
        super().__init__()
        self.embed_dim = embed_dim

    def forward(self, u: torch.Tensor) -> torch.Tensor:
        """
        Args:
            u: Time values [batch]

        Returns:
            Time embeddings [batch, embed_dim]
        """
        half_dim = self.embed_dim // 2
        emb = math.log(10000) / (half_dim - 1)
        emb = torch.exp(torch.arange(half_dim, device=u.device) * -emb)
        emb = u.unsqueeze(-1) * emb.unsqueeze(0)
        emb = torch.cat([torch.sin(emb), torch.cos(emb)], dim=-1)
        return emb
