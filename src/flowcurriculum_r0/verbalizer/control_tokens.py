"""Control tokens for curriculum-guided generation."""
from __future__ import annotations

from typing import Any


class ControlTokens:
    """Control tokens for guiding LLM generation."""

    # Difficulty control
    EASY = "<|difficulty:easy|>"
    MEDIUM = "<|difficulty:medium|>"
    HARD = "<|difficulty:hard|>"

    # Domain control
    RESTAURANT = "<|domain:restaurant|>"
    TRAVEL = "<|domain:travel|>"
    SHOPPING = "<|domain:shopping|>"
    FINANCE = "<|domain:finance|>"

    # Complexity control
    SIMPLE = "<|complexity:simple|>"
    MODERATE = "<|complexity:moderate|>"
    COMPLEX = "<|complexity:complex|>"

    @classmethod
    def build_prompt_with_controls(
        cls,
        base_prompt: str,
        difficulty: str | None = None,
        domain: str | None = None,
        complexity: str | None = None,
    ) -> str:
        """Build prompt with control tokens.

        Args:
            base_prompt: Base prompt text
            difficulty: Difficulty level
            domain: Task domain
            complexity: Task complexity

        Returns:
            Prompt with control tokens prepended
        """
        tokens = []

        if difficulty:
            token_map = {"easy": cls.EASY, "medium": cls.MEDIUM, "hard": cls.HARD}
            tokens.append(token_map.get(difficulty, ""))

        if domain:
            token_map = {
                "restaurant": cls.RESTAURANT,
                "travel": cls.TRAVEL,
                "shopping": cls.SHOPPING,
                "finance": cls.FINANCE,
            }
            tokens.append(token_map.get(domain, ""))

        if complexity:
            token_map = {"simple": cls.SIMPLE, "moderate": cls.MODERATE, "complex": cls.COMPLEX}
            tokens.append(token_map.get(complexity, ""))

        # Prepend tokens
        control_prefix = " ".join(t for t in tokens if t)
        if control_prefix:
            return f"{control_prefix}\n\n{base_prompt}"
        return base_prompt


def apply_soft_prompts(
    prompt: str,
    blueprint: dict[str, Any],
) -> str:
    """Apply soft prompts based on blueprint.

    Args:
        prompt: Base prompt
        blueprint: Task blueprint

    Returns:
        Prompt with soft prompt guidance
    """
    # Extract blueprint features
    depth = blueprint.get("call_depth", 1)
    constraints = blueprint.get("constraint_count", 0)
    domain = blueprint.get("domain", "unknown")

    # Build soft prompt
    soft_prompt = f"Generate a {domain} task"

    if depth >= 3:
        soft_prompt += " with multiple steps"
    elif depth >= 2:
        soft_prompt += " with a few steps"

    if constraints >= 2:
        soft_prompt += " and several constraints"
    elif constraints >= 1:
        soft_prompt += " and some constraints"

    soft_prompt += ":\n\n"

    return soft_prompt + prompt
