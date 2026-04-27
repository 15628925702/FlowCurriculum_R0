"""LLM-based task generator for Tool-R0 baseline."""
from __future__ import annotations

from typing import Any

from flowcurriculum_r0.baseline.llm_api import call_openai_api


class LLMGenerator:
    """LLM-based task generator."""

    def __init__(self, model: str = "gpt-4", temperature: float = 0.7):
        """Initialize generator.

        Args:
            model: LLM model name
            temperature: Sampling temperature
        """
        self.model = model
        self.temperature = temperature

    def generate_task(
        self,
        domain: str,
        difficulty_hint: str | None = None,
        blueprint_hint: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Generate a task using LLM.

        Args:
            domain: Task domain (e.g., "restaurant", "travel")
            difficulty_hint: Optional difficulty hint
            blueprint_hint: Optional blueprint to guide generation

        Returns:
            Generated task with prompt and metadata
        """
        # Build prompt
        prompt = self._build_generation_prompt(domain, difficulty_hint, blueprint_hint)

        # Call LLM (placeholder - would use actual API)
        response = self._call_llm(prompt)

        # Parse response
        task = self._parse_task_response(response)

        return task

    def _build_generation_prompt(
        self,
        domain: str,
        difficulty_hint: str | None,
        blueprint_hint: dict[str, Any] | None,
    ) -> str:
        """Build generation prompt."""
        prompt = f"Generate a {domain} task"

        if difficulty_hint:
            prompt += f" with {difficulty_hint} difficulty"

        if blueprint_hint:
            prompt += f"\nBlueprint constraints: {blueprint_hint}"

        prompt += "\n\nGenerate a task description:"

        return prompt

    def _call_llm(self, prompt: str) -> str:
        """Call LLM API.

        In production, this calls OpenAI/Anthropic API.
        Falls back to placeholder if API unavailable.
        """
        return call_openai_api(
            prompt=prompt,
            model=self.model,
            temperature=self.temperature,
        )

    def _parse_task_response(self, response: str) -> dict[str, Any]:
        """Parse LLM response into task."""
        return {
            "task_id": f"gen_{hash(response) % 10000}",
            "prompt": response,
            "domain": "restaurant",
            "source": "llm_generator",
        }
