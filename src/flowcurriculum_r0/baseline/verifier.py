"""Simple verifier for Tool-R0 baseline."""
from __future__ import annotations

from typing import Any


class SimpleVerifier:
    """Rule-based task verifier."""

    def __init__(self, strict: bool = False):
        """Initialize verifier.

        Args:
            strict: Whether to use strict verification rules
        """
        self.strict = strict

    def verify_execution(
        self,
        task: dict[str, Any],
        execution: dict[str, Any],
    ) -> dict[str, Any]:
        """Verify task execution result.

        Args:
            task: Task specification
            execution: Execution result from solver

        Returns:
            Verification result with accepted status and feedback
        """
        # Check basic success
        if not execution.get("success"):
            return {
                "accepted": False,
                "feedback": "Execution failed",
                "error_type": "execution_failure",
            }

        # Check output format
        output = execution.get("output", "")
        if not output or len(output) < 10:
            return {
                "accepted": False,
                "feedback": "Output too short or empty",
                "error_type": "format",
            }

        # Check steps
        steps = execution.get("steps", [])
        if self.strict and len(steps) < 2:
            return {
                "accepted": False,
                "feedback": "Insufficient steps",
                "error_type": "structural",
            }

        # Accept
        return {
            "accepted": True,
            "feedback": "Task completed successfully",
            "error_type": None,
        }
