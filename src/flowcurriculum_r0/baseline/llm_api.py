"""OpenAI API integration for LLM Generator and Solver."""
from __future__ import annotations

import os
from typing import Any


def call_openai_api(
    prompt: str,
    model: str = "gpt-4",
    temperature: float = 0.7,
    max_tokens: int = 500,
) -> str:
    """Call OpenAI API.

    Args:
        prompt: Input prompt
        model: Model name
        temperature: Sampling temperature
        max_tokens: Maximum tokens to generate

    Returns:
        Generated text
    """
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        # Fallback to placeholder
        return _placeholder_response(prompt)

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

    except ImportError:
        print("Warning: openai package not installed, using placeholder")
        return _placeholder_response(prompt)

    except Exception as e:
        print(f"Warning: OpenAI API call failed: {e}, using placeholder")
        return _placeholder_response(prompt)


def _placeholder_response(prompt: str) -> str:
    """Placeholder response when API is unavailable."""
    if "Generate" in prompt or "task" in prompt.lower():
        return "Book a table at an Italian restaurant for 4 people at 7pm"
    else:
        return "1. Search for Italian restaurants\n2. Check availability\n3. Book table"
