"""Generator bridge for flow-guided curriculum."""
from __future__ import annotations

from typing import Any

from flowcurriculum_r0.baseline.llm_generator import LLMGenerator


class GeneratorBridge:
    """Bridge between flow sampler and LLM generator."""

    def __init__(self, generator: LLMGenerator):
        """Initialize bridge.

        Args:
            generator: LLM generator instance
        """
        self.generator = generator

    def generate_from_blueprint(
        self,
        blueprint: dict[str, Any],
    ) -> dict[str, Any]:
        """Generate task from blueprint.

        Args:
            blueprint: Task blueprint from flow sampler

        Returns:
            Generated task
        """
        # Extract blueprint features
        domain = blueprint.get("domain", "unknown")
        difficulty = self._estimate_difficulty(blueprint)

        # Build hint for generator
        blueprint_hint = {
            "domain": domain,
            "complexity": blueprint.get("call_depth", 1),
            "constraints": blueprint.get("constraint_count", 0),
        }

        # Generate task
        task = self.generator.generate_task(
            domain=domain,
            difficulty_hint=difficulty,
            blueprint_hint=blueprint_hint,
        )

        # Attach blueprint metadata
        task["blueprint"] = blueprint

        return task

    def _estimate_difficulty(self, blueprint: dict[str, Any]) -> str:
        """Estimate difficulty from blueprint."""
        depth = blueprint.get("call_depth", 1)
        constraints = blueprint.get("constraint_count", 0)

        if depth >= 3 or constraints >= 2:
            return "hard"
        elif depth >= 2 or constraints >= 1:
            return "medium"
        else:
            return "easy"
