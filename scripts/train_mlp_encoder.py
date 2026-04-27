"""Train MLP blueprint encoder on task buffer."""
import sys
from pathlib import Path

from flowcurriculum_r0.blueprint import MLPBlueprintEncoder
from flowcurriculum_r0.buffer import TaskBuffer
from flowcurriculum_r0.common.config import load_config


def main():
    if len(sys.argv) < 2:
        print("Usage: python train_mlp_encoder.py <config.json>")
        sys.exit(1)

    config = load_config(sys.argv[1])
    buffer_path = config["buffer_path"]
    output_path = config["encoder_checkpoint"]
    latent_dim = config.get("latent_dim", 128)
    embed_dim = config.get("embed_dim", 16)
    hidden_dim = config.get("hidden_dim", 64)

    buffer = TaskBuffer(buffer_path)
    blueprints = buffer.blueprints.load()

    if not blueprints:
        print("No blueprints found in buffer")
        sys.exit(1)

    print(f"Training MLP encoder on {len(blueprints)} blueprints")
    encoder = MLPBlueprintEncoder(latent_dim, embed_dim, hidden_dim)
    encoder.fit_vocab(blueprints)

    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    encoder.save(output_path)
    print(f"Saved encoder to {output_path}")


if __name__ == "__main__":
    main()
