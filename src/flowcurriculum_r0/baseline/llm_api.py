"""LLM API integration for Generator and Solver."""
from __future__ import annotations

import os
from typing import Any


def call_openai_api(
    prompt: str,
    model: str = "gpt-4",
    temperature: float = 0.7,
    max_tokens: int = 500,
) -> str:
    """Call LLM API (supports OpenAI, local models, etc).

    Args:
        prompt: Input prompt
        model: Model name
        temperature: Sampling temperature
        max_tokens: Maximum tokens to generate

    Returns:
        Generated text
    """
    # Check for local model first
    local_model_path = os.environ.get("LOCAL_MODEL_PATH")
    if local_model_path:
        return _call_local_model(prompt, local_model_path, temperature, max_tokens)

    # Try OpenAI API
    api_key = os.environ.get("OPENAI_API_KEY")
    if api_key:
        return _call_openai(prompt, model, temperature, max_tokens, api_key)

    # Fallback to placeholder
    return _placeholder_response(prompt)


def _call_openai(prompt, model, temperature, max_tokens, api_key):
    """Call OpenAI API."""
    try:
        import openai
        client = openai.OpenAI(api_key=api_key)
        response = client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": prompt}],
            temperature=temperature,
            max_tokens=max_tokens,
        )
        return response.choices[0].message.content
    except Exception as e:
        print(f"Warning: OpenAI API failed: {e}")
        return _placeholder_response(prompt)


def _call_local_model(prompt, model_path, temperature, max_tokens):
    """Call local model via OpenAI-compatible API (vLLM server)."""
    try:
        import openai

        # Use local vLLM server (OpenAI-compatible)
        base_url = os.environ.get("LOCAL_MODEL_BASE_URL", "http://127.0.0.1:8000/v1")
        api_key = os.environ.get("LOCAL_MODEL_API_KEY", "EMPTY")
        model_name = os.path.basename(model_path)

        client = openai.OpenAI(base_url=base_url, api_key=api_key)
        response = client.chat.completions.create(
            model=model_name,
            messages=[{"role": "user", "content": prompt}],
            temperature=temperature,
            max_tokens=max_tokens,
        )
        return response.choices[0].message.content

    except Exception as e:
        print(f"Warning: Local model API failed: {e}")
        return _placeholder_response(prompt)


def _placeholder_response(prompt: str) -> str:
    """Placeholder response when API is unavailable."""
    if "Generate" in prompt or "task" in prompt.lower():
        return "Book a table at an Italian restaurant for 4 people at 7pm"
    else:
        return "1. Search for Italian restaurants\n2. Check availability\n3. Book table"
