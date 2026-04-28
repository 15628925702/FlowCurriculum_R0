"""LLM-based task solver for Tool-R0 baseline."""
from __future__ import annotations

from typing import Any

from flowcurriculum_r0.baseline.llm_api import call_openai_api
from flowcurriculum_r0.baseline.local_runtime import get_local_runtime


class LLMSolver:
    """LLM-based task solver."""

    def __init__(
        self,
        model: str = "gpt-4",
        temperature: float = 0.0,
        use_tools: bool = False,
        backend: str = "api",
        local_model_path: str | None = None,
        adapter_path: str | None = None,
    ):
        """Initialize solver.

        Args:
            model: LLM model name
            temperature: Sampling temperature
            use_tools: Whether to output tool calls
            backend: `api` or `hf_local_adapter`
            local_model_path: Optional local model path for HF backend
            adapter_path: Optional initial LoRA adapter path
        """
        self.model = model
        self.temperature = temperature
        self.use_tools = use_tools
        self.backend = backend
        self.local_model_path = local_model_path
        self.runtime = None

        if self.backend == "hf_local_adapter":
            self.runtime = get_local_runtime(model_path=local_model_path)
            if adapter_path:
                self.runtime.reload_adapter(adapter_path)

    def solve_task(
        self,
        task_prompt: str,
        tools: list[dict[str, Any]] | None = None,
        temperature_override: float | None = None,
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
        response = self._call_llm(prompt, temperature_override=temperature_override)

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

        if self.use_tools and tools:
            prompt += "Available tools:\n"
            for tool in tools:
                prompt += f"- {tool.get('name')}: {tool.get('description')}\n"
                params = tool.get('parameters', {})
                if params:
                    param_list = [f"{k} ({v.get('type', 'any')})" for k, v in params.items()]
                    prompt += f"  Parameters: {', '.join(param_list)}\n"
            prompt += "\nIMPORTANT: You MUST use the tools to solve this task.\n"
            prompt += "Output format (required):\n"
            prompt += "<tool>tool_name(param1=\"value1\", param2=\"value2\")</tool>\n\n"
            prompt += "Example:\n"
            prompt += "<tool>search_restaurants(cuisine=\"Italian\", location=\"NYC\")</tool>\n"
            prompt += "<tool>book_table(restaurant_id=\"rest_1\", date=\"2026-05-01\", time=\"19:00\", party_size=4)</tool>\n\n"
            prompt += "Now solve the task using the tools:\n"
        else:
            prompt += "Solve the task step by step. Provide at least 3 detailed steps:\n"
            prompt += "Step 1:"

        return prompt

    def _call_llm(self, prompt: str, temperature_override: float | None = None) -> str:
        """Call LLM API.

        In production, this calls OpenAI/Anthropic API.
        Falls back to placeholder if API unavailable.
        """
        temperature = self.temperature if temperature_override is None else temperature_override
        if self.backend == "hf_local_adapter":
            assert self.runtime is not None
            return self.runtime.generate(
                prompt,
                temperature=temperature,
                max_new_tokens=256,
                use_adapter=True,
            )
        return call_openai_api(
            prompt=prompt,
            model=self.model,
            temperature=temperature,
        )

    def reload_adapter(self, adapter_path: str) -> None:
        if self.backend != "hf_local_adapter":
            raise RuntimeError("reload_adapter is only supported for hf_local_adapter backend")
        assert self.runtime is not None
        self.runtime.reload_adapter(adapter_path)

    def _parse_solver_response(self, response: str) -> dict[str, Any]:
        """Parse LLM response into execution result."""
        # Consider successful if we got a non-empty response
        lines = [line.strip() for line in response.split("\n") if line.strip()]
        success = len(response.strip()) > 0

        return {
            "success": success,
            "output": response,
            "steps": lines,
        }
