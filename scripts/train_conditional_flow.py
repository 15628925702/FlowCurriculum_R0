"""Train conditional flow model."""
import sys
from pathlib import Path

from flowcurriculum_r0.common.config import load_config, project_root
from flowcurriculum_r0.flow.conditional_training import train_conditional_flow


def main():
    if len(sys.argv) < 2:
        print("Usage: python train_conditional_flow.py <config.json>")
        sys.exit(1)

    root = project_root()
    config = load_config(root / sys.argv[1])
    result = train_conditional_flow(config, root)

    print(f"Trained conditional flow:")
    print(f"  Records: {result['records']}")
    print(f"  Latent dim: {result['latent_dim']}")
    print(f"  Train MSE: {result['train_mse']:.6f}")
    print(f"  Checkpoint: {result['checkpoint_path']}")


if __name__ == "__main__":
    main()
