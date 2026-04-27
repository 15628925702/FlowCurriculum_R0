"""Latent trajectory visualization."""
from __future__ import annotations

from pathlib import Path
from typing import Any


def plot_latent_trajectory(
    trajectory_records: list[dict[str, Any]],
    output_path: Path,
) -> None:
    """Plot latent trajectory in 2D PCA space.

    Args:
        trajectory_records: List of trajectory records with latent vectors
        output_path: Path to save the plot
    """
    try:
        import matplotlib.pyplot as plt
        import numpy as np
        from sklearn.decomposition import PCA
    except ImportError:
        print("matplotlib/sklearn not installed, skipping visualization")
        return

    # Extract latent vectors
    latents = []
    for record in trajectory_records:
        z = record.get("z_current")
        if z is not None:
            latents.append(z)

    if len(latents) < 2:
        print("Not enough latent vectors for trajectory visualization")
        return

    latents = np.array(latents)

    # PCA to 2D
    pca = PCA(n_components=2)
    latents_2d = pca.fit_transform(latents)

    # Plot
    fig, ax = plt.subplots(figsize=(10, 8))

    # Trajectory line
    ax.plot(latents_2d[:, 0], latents_2d[:, 1], "b-", alpha=0.5, linewidth=1)

    # Points colored by time
    scatter = ax.scatter(
        latents_2d[:, 0],
        latents_2d[:, 1],
        c=range(len(latents_2d)),
        cmap="viridis",
        s=50,
        alpha=0.7,
    )

    # Mark start and end
    ax.scatter(latents_2d[0, 0], latents_2d[0, 1], c="green", s=200, marker="o", label="Start", zorder=5)
    ax.scatter(latents_2d[-1, 0], latents_2d[-1, 1], c="red", s=200, marker="*", label="End", zorder=5)

    ax.set_xlabel(f"PC1 ({pca.explained_variance_ratio_[0]:.1%} var)", fontsize=12)
    ax.set_ylabel(f"PC2 ({pca.explained_variance_ratio_[1]:.1%} var)", fontsize=12)
    ax.set_title("Latent Trajectory (PCA projection)", fontsize=14, fontweight="bold")
    ax.legend()
    ax.grid(True, alpha=0.3)

    plt.colorbar(scatter, ax=ax, label="Time step")
    plt.tight_layout()

    output_path.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(output_path, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"Latent trajectory saved to {output_path}")
