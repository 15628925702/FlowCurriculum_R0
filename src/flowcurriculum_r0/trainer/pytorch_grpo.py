"""PyTorch-based GRPO trainer implementation."""
from __future__ import annotations

from pathlib import Path
from typing import Any


class PyTorchGRPOTrainer:
    """PyTorch-based GRPO trainer for Solver policy optimization."""

    def __init__(
        self,
        model_name: str = "gpt2",
        learning_rate: float = 1e-5,
        batch_size: int = 8,
        num_epochs: int = 3,
    ):
        """Initialize PyTorch GRPO trainer.

        Args:
            model_name: Base model name
            learning_rate: Learning rate
            batch_size: Batch size
            num_epochs: Number of training epochs
        """
        self.model_name = model_name
        self.learning_rate = learning_rate
        self.batch_size = batch_size
        self.num_epochs = num_epochs
        self.model = None
        self.optimizer = None
        self.tokenizer = None

    def train(
        self,
        tasks: list[dict[str, Any]],
        executions: list[dict[str, Any]],
        output_dir: Path,
    ) -> dict[str, Any]:
        """Train Solver policy using PyTorch GRPO.

        Args:
            tasks: Training tasks
            executions: Execution results with rewards
            output_dir: Output directory for checkpoints

        Returns:
            Training metrics
        """
        try:
            import torch
            from transformers import AutoModelForCausalLM, AutoTokenizer
        except ImportError as exc:
            raise RuntimeError("PyTorch GRPO backend requires torch and transformers") from exc

        # Load model
        if self.model is None:
            self.model = AutoModelForCausalLM.from_pretrained(self.model_name)
            self.tokenizer = AutoTokenizer.from_pretrained(self.model_name)
            if self.tokenizer.pad_token is None:
                self.tokenizer.pad_token = self.tokenizer.eos_token
            self.optimizer = torch.optim.Adam(self.model.parameters(), lr=self.learning_rate)

        # Group by task
        task_groups = self._group_by_task(tasks, executions)

        # Compute advantages
        advantages = self._compute_advantages(task_groups)

        # Training loop
        total_loss = 0.0
        total_updates = 0
        for epoch in range(self.num_epochs):
            epoch_loss, epoch_updates = self._train_epoch(task_groups, advantages)
            total_loss += epoch_loss
            total_updates += epoch_updates

        avg_loss = total_loss / self.num_epochs if self.num_epochs > 0 else 0.0

        # Save checkpoint
        checkpoint_path = output_dir / "solver_pytorch.pt"
        self._save_checkpoint(checkpoint_path)

        return {
            "num_tasks": len(tasks),
            "num_groups": len(task_groups),
            "avg_loss": avg_loss,
            "loss": avg_loss,
            "num_updates": total_updates,
            "backend": "pytorch",
            "checkpoint_path": str(checkpoint_path),
        }

    def _train_epoch(
        self,
        task_groups: dict[str, list[dict[str, Any]]],
        advantages: dict[str, float],
    ) -> tuple[float, int]:
        """Train one epoch."""
        total_loss = 0.0
        num_batches = 0

        for task_id, execs in task_groups.items():
            if not execs:
                continue

            advantage = advantages.get(task_id, 0.0)

            if abs(advantage) < 1e-8:
                continue

            # Get first execution
            exec_data = execs[0]
            prompt = exec_data.get("prompt", "")
            output = exec_data.get("output", "")
            if not prompt and not output:
                continue

            # Tokenize
            inputs = self.tokenizer(
                prompt + "\n" + output,
                return_tensors="pt",
                truncation=True,
                max_length=512,
                padding=True,
            )

            # Forward pass
            outputs = self.model(**inputs, labels=inputs["input_ids"])
            loss = outputs.loss

            # Weight by advantage
            weighted_loss = loss * abs(advantage)

            # Backward pass
            self.optimizer.zero_grad()
            weighted_loss.backward()
            self.optimizer.step()

            total_loss += weighted_loss.item()
            num_batches += 1

        return (total_loss / num_batches if num_batches > 0 else 0.0, num_batches)

    def _group_by_task(
        self,
        tasks: list[dict[str, Any]],
        executions: list[dict[str, Any]],
    ) -> dict[str, list[dict[str, Any]]]:
        """Group executions by task."""
        groups = {}
        for task in tasks:
            task_id = task["task_id"]
            task_execs = [ex for ex in executions if ex.get("task_id") == task_id]
            if task_execs:
                # Add prompt to execution
                for ex in task_execs:
                    ex["prompt"] = task.get("query", "")
                groups[task_id] = task_execs
        return groups

    def _compute_advantages(
        self,
        task_groups: dict[str, list[dict[str, Any]]],
    ) -> dict[str, float]:
        """Compute group-relative advantages."""
        advantages = {}
        for task_id, execs in task_groups.items():
            rewards = [ex.get("reward", 0.0) for ex in execs]
            if rewards:
                mean_reward = sum(rewards) / len(rewards)
                advantages[task_id] = rewards[0] - mean_reward
        return advantages

    def _save_checkpoint(self, path: Path) -> None:
        """Save PyTorch checkpoint."""
        import torch

        path.parent.mkdir(parents=True, exist_ok=True)
        torch.save({
            "model_state_dict": self.model.state_dict(),
            "optimizer_state_dict": self.optimizer.state_dict(),
            "model_name": self.model_name,
        }, path)
