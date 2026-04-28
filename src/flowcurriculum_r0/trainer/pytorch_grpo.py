"""PyTorch + PEFT GRPO trainer for adapter-based solver updates."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import torch
from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training
from transformers import Trainer, TrainingArguments

from flowcurriculum_r0.baseline.local_runtime import LANGUAGE_LORA_TARGET_MODULES, load_base_model, load_tokenizer


class PyTorchGRPOTrainer:
    """Adapter-based GRPO-style trainer.

    This trainer does not overwrite the base Qwen weights. It trains a LoRA
    adapter on top of the same base model family used by the online solver and
    emits an adapter directory that the solver can reload.
    """

    def __init__(
        self,
        model_name: str,
        learning_rate: float = 1e-5,
        batch_size: int = 4,
        num_epochs: int = 1,
        adapter_rank: int = 8,
        adapter_alpha: int = 16,
        adapter_dropout: float = 0.05,
    ):
        self.model_name = model_name
        self.learning_rate = learning_rate
        self.batch_size = batch_size
        self.num_epochs = num_epochs
        self.adapter_rank = adapter_rank
        self.adapter_alpha = adapter_alpha
        self.adapter_dropout = adapter_dropout
        self.tokenizer = load_tokenizer(model_name)

    def train(
        self,
        tasks: list[dict[str, Any]],
        executions: list[dict[str, Any]],
        output_dir: Path,
    ) -> dict[str, Any]:
        dataset_rows = self._build_training_rows(tasks, executions)
        output_dir.mkdir(parents=True, exist_ok=True)
        adapter_dir = output_dir / "latest_adapter"

        if not dataset_rows:
            adapter_dir.mkdir(parents=True, exist_ok=True)
            self._write_adapter_metadata(adapter_dir, {"reason": "no_training_rows"})
            return {
                "num_tasks": len(tasks),
                "num_groups": 0,
                "avg_loss": 0.0,
                "loss": 0.0,
                "num_updates": 0,
                "backend": "pytorch_peft",
                "adapter_path": None,
            }

        model = load_base_model(
            model_path=self.model_name,
            device="cuda" if torch.cuda.is_available() else "cpu",
            load_in_4bit=torch.cuda.is_available(),
            for_training=True,
        )
        model = prepare_model_for_kbit_training(model)
        lora_config = LoraConfig(
            r=self.adapter_rank,
            lora_alpha=self.adapter_alpha,
            lora_dropout=self.adapter_dropout,
            bias="none",
            target_modules=LANGUAGE_LORA_TARGET_MODULES,
            task_type="CAUSAL_LM",
        )
        model = get_peft_model(model, lora_config)

        tokenized_rows = [self._tokenize_row(row) for row in dataset_rows]
        train_dataset = _ListDataset(tokenized_rows)

        args = TrainingArguments(
            output_dir=str(output_dir / "hf_trainer_tmp"),
            per_device_train_batch_size=self.batch_size,
            num_train_epochs=self.num_epochs,
            learning_rate=self.learning_rate,
            logging_steps=1,
            save_strategy="no",
            report_to=[],
            remove_unused_columns=False,
            bf16=torch.cuda.is_available(),
            fp16=False,
        )

        trainer = Trainer(
            model=model,
            args=args,
            train_dataset=train_dataset,
            data_collator=_collate_tokenized_rows,
        )
        result = trainer.train()
        model.save_pretrained(adapter_dir)
        self.tokenizer.save_pretrained(adapter_dir)
        self._write_adapter_metadata(
            adapter_dir,
            {
                "base_model": self.model_name,
                "num_rows": len(dataset_rows),
                "train_loss": float(result.training_loss),
            },
        )

        return {
            "num_tasks": len(tasks),
            "num_groups": len(dataset_rows),
            "avg_loss": float(result.training_loss),
            "loss": float(result.training_loss),
            "num_updates": len(dataset_rows),
            "backend": "pytorch_peft",
            "adapter_path": str(adapter_dir),
        }

    def _build_training_rows(
        self,
        tasks: list[dict[str, Any]],
        executions: list[dict[str, Any]],
    ) -> list[dict[str, Any]]:
        print(f"    DEBUG GRPO: tasks={len(tasks)}, executions={len(executions)}")
        task_lookup = {task["task_id"]: task for task in tasks if "task_id" in task}
        grouped: dict[str, list[dict[str, Any]]] = {}
        for execution in executions:
            task_id = execution.get("task_id")
            if task_id and task_id in task_lookup:
                grouped.setdefault(task_id, []).append(execution)

        print(f"    DEBUG GRPO: grouped into {len(grouped)} task groups")
        rows = []
        for task_id, task_execs in grouped.items():
            print(f"    DEBUG GRPO: task {task_id} has {len(task_execs)} executions")
            rewards = [float(ex.get("reward", 0.0)) for ex in task_execs]
            print(f"    DEBUG GRPO: rewards={rewards}")
            mean_reward = sum(rewards) / len(rewards) if rewards else 0.0
            prompt = str(task_lookup[task_id].get("query", "")).strip()
            if not prompt:
                print(f"      Skipped task {task_id}: empty prompt")
                continue
            for idx, execution in enumerate(task_execs):
                advantage = float(execution.get("reward", 0.0)) - mean_reward
                print(f"      Sample {idx}: reward={execution.get('reward'):.4f}, advantage={advantage:.4f}")
                if advantage <= 0:
                    print(f"        Skipped (advantage <= 0)")
                    continue
                # Extract output from trace field (TaskExecutionRecord stores it there)
                trace = execution.get("trace", [])
                output = str(trace[0].get("output", "") if trace else "").strip()
                print(f"        Output length: {len(output)}")
                if not output:
                    print(f"        Skipped (empty output)")
                    continue
                rows.append(
                    {
                        "task_id": task_id,
                        "prompt": prompt,
                        "output": output,
                        "weight": max(0.05, advantage),
                    }
                )
                print(f"        Added to training rows")
        print(f"    DEBUG GRPO: built {len(rows)} training rows")
        return rows

    def _tokenize_row(self, row: dict[str, Any]) -> dict[str, Any]:
        prompt = row["prompt"]
        output = row["output"]
        full_text = self._format_chat(prompt, output)
        tokenized = self.tokenizer(
            full_text,
            truncation=True,
            max_length=1024,
            padding=False,
            return_tensors=None,
        )
        tokenized["labels"] = list(tokenized["input_ids"])
        tokenized["weight"] = float(row["weight"])
        return tokenized

    def _format_chat(self, prompt: str, output: str) -> str:
        messages = [
            {"role": "user", "content": prompt},
            {"role": "assistant", "content": output},
        ]
        if hasattr(self.tokenizer, "apply_chat_template"):
            return self.tokenizer.apply_chat_template(
                messages,
                tokenize=False,
                add_generation_prompt=False,
            )
        return prompt + "\n" + output

    @staticmethod
    def _write_adapter_metadata(adapter_dir: Path, payload: dict[str, Any]) -> None:
        (adapter_dir / "adapter_metadata.json").write_text(
            json.dumps(payload, indent=2),
            encoding="utf-8",
        )


class _ListDataset:
    def __init__(self, rows: list[dict[str, Any]]):
        self.rows = rows

    def __len__(self) -> int:
        return len(self.rows)

    def __getitem__(self, index: int) -> dict[str, Any]:
        return self.rows[index]


def _collate_tokenized_rows(rows: list[dict[str, Any]]) -> dict[str, torch.Tensor]:
    max_len = max(len(row["input_ids"]) for row in rows)
    input_ids = []
    attention_mask = []
    labels = []
    for row in rows:
        pad_len = max_len - len(row["input_ids"])
        input_ids.append(row["input_ids"] + [0] * pad_len)
        attention_mask.append(row["attention_mask"] + [0] * pad_len)
        labels.append(row["labels"] + [-100] * pad_len)
    return {
        "input_ids": torch.tensor(input_ids, dtype=torch.long),
        "attention_mask": torch.tensor(attention_mask, dtype=torch.long),
        "labels": torch.tensor(labels, dtype=torch.long),
    }
