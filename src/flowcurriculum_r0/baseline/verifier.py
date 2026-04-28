"""Simple verifier for Tool-R0 baseline."""
from __future__ import annotations

import random
from typing import Any


class SimpleVerifier:
    """Rule-based task verifier."""

    def __init__(self, strict: bool = False, failure_rate: float = 0.0, use_tools: bool = False):
        """Initialize verifier.

        Args:
            strict: Whether to use strict verification rules
            failure_rate: Random failure rate (0.0-1.0) to simulate difficulty
            use_tools: Whether to verify tool calls
        """
        self.strict = strict
        self.failure_rate = failure_rate
        self.use_tools = use_tools

    def verify_execution(
        self,
        task: dict[str, Any],
        execution: dict[str, Any],
        api_simulator: Any = None,
    ) -> dict[str, Any]:
        """Verify task execution result.

        Args:
            task: Task specification
            execution: Execution result from solver
            api_simulator: Optional API simulator for tool verification

        Returns:
            Verification result with accepted status and feedback
        """
        # Check basic success
        if not execution.get("success"):
            return {
                "accepted": False,
                "feedback": "Execution failed",
                "error_type": "invalid",
                "reward": 0.0,
            }

        # Check output format
        output = execution.get("output", "")
        if not output or len(output) < 10:
            return {
                "accepted": False,
                "feedback": "Output too short or empty",
                "error_type": "format",
                "reward": 0.0,
            }

        # Tool-use verification
        if self.use_tools and api_simulator:
            return self._verify_tool_use(task, execution, api_simulator)

        # Strict mode checks
        if self.strict:
            # Check minimum steps
            steps = execution.get("steps", [])
            if len(steps) < 3:
                return {
                    "accepted": False,
                    "feedback": "Too simple - requires at least 3 steps",
                    "error_type": "too_simple",
                    "reward": 0.0,
                }

            # Check output length
            if len(output) < 50:
                return {
                    "accepted": False,
                    "feedback": "Insufficient output detail",
                    "error_type": "insufficient_output",
                    "reward": 0.3,
                }

            # Check for error keywords
            error_keywords = ["error", "failed", "cannot", "unable", "invalid"]
            if any(word in output.lower() for word in error_keywords):
                return {
                    "accepted": False,
                    "feedback": "Output contains error indicators",
                    "error_type": "execution_error",
                    "reward": 0.2,
                }

        # Random failure to simulate task difficulty
        if self.failure_rate > 0 and random.random() < self.failure_rate:
            error_types = ["logic_error", "quality_issue", "incomplete"]
            return {
                "accepted": False,
                "feedback": f"Quality check failed: {random.choice(error_types)}",
                "error_type": random.choice(error_types),
                "reward": random.uniform(0.1, 0.5),
            }

        # Accept with quality-based reward
        # Give partial credit based on output quality
        base_reward = 1.0

        # Penalize if missing optional calls
        if oracle_spec.get("must_check_menu") and "get_menu" not in called_names:
            base_reward *= 0.9

        # Reward bonus for extra helpful calls
        if "get_menu" in called_names and not oracle_spec.get("must_check_menu"):
            base_reward *= 1.05

        # Small random variation to ensure diversity in group rewards
        import random
        reward_variation = random.uniform(0.95, 1.05)
        final_reward = min(1.0, base_reward * reward_variation)

        return {
            "accepted": True,
            "feedback": "Task completed successfully",
            "error_type": None,
            "reward": final_reward,
        }

    def _verify_tool_use(
        self,
        task: dict[str, Any],
        execution: dict[str, Any],
        api_simulator: Any,
    ) -> dict[str, Any]:
        """Verify tool-use task execution.

        Args:
            task: Task with tool menu
            execution: Execution with tool calls
            api_simulator: API simulator

        Returns:
            Verification result
        """
        from flowcurriculum_r0.tools.parser import parse_tool_calls

        output = execution.get("output", "")

        # Parse tool calls
        calls = parse_tool_calls(output)

        if len(calls) == 0:
            return {
                "accepted": False,
                "feedback": "No tool calls found in output",
                "error_type": "no_tool_calls",
                "reward": 0.0,
            }

        # Execute tool calls
        results = []
        observed_calls = []
        for call in calls:
            try:
                result = api_simulator.execute(call["api"], call["params"])
                results.append(result)
                observed_calls.append(call)
            except Exception as e:
                return {
                    "accepted": False,
                    "feedback": f"Tool execution error: {str(e)}",
                    "error_type": "execution_error",
                    "reward": 0.0,
                }

        # Check for API errors
        if any("error" in r for r in results):
            return {
                "accepted": False,
                "feedback": "Tool API returned error",
                "error_type": "api_error",
                "reward": 0.3,
            }

        # Check oracle_spec or gold_calls for strict verification
        oracle_spec = task.get("oracle_spec", {})
        gold_calls = task.get("gold_calls", [])

        # Build oracle_spec from gold_calls if not present
        if not oracle_spec and gold_calls:
            oracle_spec = {
                "required_calls": [call["name"] for call in gold_calls],
                "optional_calls": [],
                "required_params": {call["name"]: call.get("arguments", {}) for call in gold_calls}
            }

        if oracle_spec:
            required_calls = list(oracle_spec.get("required_calls", []))
            optional_calls = set(oracle_spec.get("optional_calls", []))
            called_names = [call["api"] for call in observed_calls]

            for required_call in required_calls:
                if required_call not in called_names:
                    return {
                        "accepted": False,
                        "feedback": f"Missing required call: {required_call}",
                        "error_type": "structural",
                        "reward": 0.0,
                    }

            for call in observed_calls:
                expected_params = oracle_spec.get("required_params", {}).get(call["api"], {})
                for key, expected_value in expected_params.items():
                    actual_value = call["params"].get(key)
                    if actual_value != expected_value:
                        return {
                            "accepted": False,
                            "feedback": f"Wrong parameter for {call['api']}.{key}",
                            "error_type": "grounding",
                            "reward": 0.0,
                        }

            if oracle_spec.get("must_check_menu") and "get_menu" not in called_names:
                return {
                    "accepted": False,
                    "feedback": "Menu inspection required before booking",
                    "error_type": "semantic",
                    "reward": 0.0,
                }

            extraneous = [name for name in called_names if name not in set(required_calls) | optional_calls]
            if extraneous:
                return {
                    "accepted": False,
                    "feedback": f"Unexpected tool calls: {', '.join(extraneous)}",
                    "error_type": "structural",
                    "reward": 0.0,
                }

        # Random failure for difficulty
        if self.failure_rate > 0 and random.random() < self.failure_rate:
            return {
                "accepted": False,
                "feedback": "Tool use quality check failed",
                "error_type": "quality_issue",
                "reward": random.uniform(0.4, 0.7),
            }

        # Success - give varied rewards to enable GRPO training
        base_reward = 1.0

        # Small random variation to ensure diversity in group rewards
        import random as rnd
        reward_variation = rnd.uniform(0.95, 1.05)
        final_reward = min(1.0, base_reward * reward_variation)

        return {
            "accepted": True,
            "feedback": f"Successfully executed {len(calls)} tool calls",
            "error_type": None,
            "reward": final_reward,
        }
