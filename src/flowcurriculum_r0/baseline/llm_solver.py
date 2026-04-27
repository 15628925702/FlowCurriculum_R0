"""LLM-based task solver for Tool-R0 baseline."""
from __future__ import annotations

from typing import Any

from flowcurriculum_r0.baseline.llm_api import call_openai_api


class LLMSolver:
    """LLM-based task solver."""

    def __init__(self, model: str = "gpt-4", temperature: float = 0.0):
        """Initialize solver.

        Args:
            model: LLM model name
            temperature: Sampling temperature
        """
        self.model = model
        self.temperature = temperature

    def solve_task(
        self,
        task_prompt: str,
        tools: list[dict[str, Any]] | None = None,
    ) -> dict[str, Any]:
        """Solve a task using LLM.

        Args:
            task_prompt: Task description
            tools: Available tools

        Returns:
            Execution result with success status and output
        """
        # Build prompt
        prompt = self._build_solver_prompt(task_prompt, tools)

        # Call LLM
        response = self._call_llm(prompt)

        # Parse response
        result = self._parse_solver_response(response)

        return result

    def _build_solver_prompt(
        self,
        task_prompt: str,
        tools: list[dict[str, Any]] | None,
    ) -> str:
        """Build solver prompt."""
        prompt = f"Task: {task_prompt}\n\n"

        if tools:
            prompt += "Available tools:\n"
            for tool in tools:
                prompt += f"- {tool.get('name')}: {tool.get('description')}\n"
            prompt += "\n"

        prompt += "Solve the task step by step:"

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

    def _parse_solver_response(self, response: str) -> dict[str, Any]:
        """Parse LLM response into execution result."""
        # Simple heuristic: if response has steps, consider it successful
        success = len(response.split("\n")) >= 2

        return {
            "success": success,
            "output": response,
            "steps": response.split("\n"),
        }
