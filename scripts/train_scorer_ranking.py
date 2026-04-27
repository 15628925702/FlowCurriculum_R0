"""Train scorer with pairwise ranking loss."""
import sys
from pathlib import Path

from flowcurriculum_r0.common.config import load_config, project_root
from flowcurriculum_r0.scorer.ranking_training import train_scorer_with_ranking_loss


def main():
    if len(sys.argv) < 2:
        print("Usage: python train_scorer_ranking.py <config.json>")
        sys.exit(1)

    root = project_root()
    config = load_config(root / sys.argv[1])
    result = train_scorer_with_ranking_loss(config, root)

    print(f"Trained scorer with ranking loss:")
    print(f"  Features: {result['features']}")
    print(f"  Labels: {result['labels']}")
    print(f"  Train MSE: {result['train_metrics']['mse']:.6f}")
    print(f"  Train Rank Corr: {result['train_metrics']['rank_correlation']:.6f}")
    print(f"  Eval MSE: {result['eval_metrics']['mse']:.6f}")
    print(f"  Eval Rank Corr: {result['eval_metrics']['rank_correlation']:.6f}")
    print(f"  Checkpoint: {result['checkpoint_path']}")


if __name__ == "__main__":
    main()
