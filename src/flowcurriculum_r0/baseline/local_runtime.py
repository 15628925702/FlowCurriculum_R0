"""Shared local HF runtime for Qwen base model plus optional LoRA adapters."""
from __future__ import annotations

import os
from pathlib import Path
from typing import Any

_RUNTIME_CACHE: dict[tuple[str, str, bool], "LocalModelRuntime"] = {}

LANGUAGE_LORA_TARGET_MODULES = [
    "q_proj",
    "k_proj",
    "v_proj",
    "o_proj",
    "gate_proj",
    "up_proj",
    "down_proj",
]


def get_local_runtime(
    *,
    model_path: str | None = None,
    device: str = "cuda",
    load_in_4bit: bool = True,
) -> "LocalModelRuntime":
    resolved_path = resolve_local_model_path(model_path)
    key = (resolved_path, device, load_in_4bit)
    if key not in _RUNTIME_CACHE:
        _RUNTIME_CACHE[key] = LocalModelRuntime(
            model_path=resolved_path,
            device=device,
            load_in_4bit=load_in_4bit,
        )
    return _RUNTIME_CACHE[key]


def resolve_local_model_path(model_path: str | None = None) -> str:
    candidate = model_path or os.environ.get("LOCAL_MODEL_PATH")
    if not candidate:
        raise ValueError("Local model path is required. Set LOCAL_MODEL_PATH or pass model_path.")
    return str(Path(candidate))


def load_base_model(
    *,
    model_path: str,
    device: str = "cuda",
    load_in_4bit: bool = True,
    for_training: bool = False,
):
    import torch
    from transformers import (
        AutoConfig,
        AutoModelForCausalLM,
        AutoModelForImageTextToText,
        BitsAndBytesConfig,
    )

    config = AutoConfig.from_pretrained(model_path, trust_remote_code=True)
    model_type = getattr(config, "model_type", "")
    model_cls: Any
    if model_type == "qwen2_5_vl":
        model_cls = AutoModelForImageTextToText
    else:
        model_cls = AutoModelForCausalLM

    kwargs: dict[str, Any] = {"trust_remote_code": True}
    if device == "cuda" and torch.cuda.is_available():
        kwargs["device_map"] = "auto"
        if load_in_4bit:
            kwargs["quantization_config"] = BitsAndBytesConfig(
                load_in_4bit=True,
                bnb_4bit_compute_dtype=torch.bfloat16,
                bnb_4bit_quant_type="nf4",
                bnb_4bit_use_double_quant=True,
            )
        else:
            kwargs["torch_dtype"] = torch.bfloat16
    else:
        kwargs["device_map"] = "cpu"
        kwargs["torch_dtype"] = torch.float32

    model = model_cls.from_pretrained(model_path, **kwargs)
    if for_training:
        model.train()
        if hasattr(model.config, "use_cache"):
            model.config.use_cache = False
    else:
        model.eval()
    return model


def load_tokenizer(model_path: str):
    from transformers import AutoTokenizer

    tokenizer = AutoTokenizer.from_pretrained(model_path, trust_remote_code=True)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token or tokenizer.pad_token or "<|endoftext|>"
    return tokenizer


class LocalModelRuntime:
    """Shared runtime around one base model and zero or more adapters."""

    def __init__(self, *, model_path: str, device: str = "cuda", load_in_4bit: bool = True):
        self.model_path = model_path
        self.device = device
        self.load_in_4bit = load_in_4bit
        self.tokenizer = load_tokenizer(model_path)
        self.base_model = load_base_model(
            model_path=model_path,
            device=device,
            load_in_4bit=load_in_4bit,
            for_training=False,
        )
        self.peft_model: Any | None = None
        self.active_adapter_name: str | None = None
        self.current_adapter_path: str | None = None

    def generate(
        self,
        prompt: str,
        *,
        temperature: float = 0.0,
        max_new_tokens: int = 256,
        use_adapter: bool = True,
    ) -> str:
        model = self.peft_model if self.peft_model is not None else self.base_model
        formatted_prompt = self._format_prompt(prompt)
        inputs = self.tokenizer(formatted_prompt, return_tensors="pt", padding=True).to(self._primary_device(model))
        generation_kwargs = {
            "max_new_tokens": max_new_tokens,
            "pad_token_id": self.tokenizer.pad_token_id,
            "eos_token_id": self.tokenizer.eos_token_id,
            "do_sample": temperature > 0,
        }
        if temperature > 0:
            generation_kwargs["temperature"] = temperature

        if self.peft_model is not None and not use_adapter:
            with self.peft_model.disable_adapter():
                outputs = model.generate(**inputs, **generation_kwargs)
        else:
            outputs = model.generate(**inputs, **generation_kwargs)

        prompt_length = inputs["input_ids"].shape[1]
        generated = outputs[0][prompt_length:]
        return self.tokenizer.decode(generated, skip_special_tokens=True).strip()

    def reload_adapter(self, adapter_path: str | None) -> None:
        from peft import PeftModel

        if not adapter_path:
            self.current_adapter_path = None
            self.active_adapter_name = None
            return
        adapter_path = str(Path(adapter_path))
        adapter_name = Path(adapter_path).name
        if self.peft_model is None:
            self.peft_model = PeftModel.from_pretrained(
                self.base_model,
                adapter_path,
                is_trainable=False,
            )
            self.active_adapter_name = "default"
        else:
            if adapter_name not in self.peft_model.peft_config:
                self.peft_model.load_adapter(adapter_path, adapter_name=adapter_name, is_trainable=False)
            self.peft_model.set_adapter(adapter_name)
            self.active_adapter_name = adapter_name
        self.current_adapter_path = adapter_path
        self.peft_model.eval()

    def _format_prompt(self, prompt: str) -> str:
        if hasattr(self.tokenizer, "apply_chat_template"):
            try:
                return self.tokenizer.apply_chat_template(
                    [{"role": "user", "content": prompt}],
                    tokenize=False,
                    add_generation_prompt=True,
                )
            except Exception:
                return prompt
        return prompt

    @staticmethod
    def _primary_device(model) -> torch.device:
        import torch

        try:
            return next(model.parameters()).device
        except StopIteration:
            return torch.device("cpu")
