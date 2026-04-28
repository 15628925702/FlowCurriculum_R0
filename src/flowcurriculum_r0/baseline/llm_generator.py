"""LLM-based task generator for Tool-R0 baseline."""
from __future__ import annotations

import random
from typing import Any

from flowcurriculum_r0.baseline.llm_api import call_openai_api
from flowcurriculum_r0.baseline.local_runtime import get_local_runtime


class LLMGenerator:
    """LLM-based task generator."""

    def __init__(
        self,
        model: str = "gpt-4",
        temperature: float = 0.7,
        use_tools: bool = False,
        backend: str = "api",
        local_model_path: str | None = None,
    ):
        """Initialize generator.

        Args:
            model: LLM model name
            temperature: Sampling temperature
            use_tools: Whether to generate tool-use tasks
            backend: `api` or `hf_local_base`
            local_model_path: Optional local model path for HF backend
        """
        self.model = model
        self.temperature = temperature
        self.use_tools = use_tools
        self.backend = backend
        self.local_model_path = local_model_path
        self.runtime = None
        self._rng = random.Random(42)

    def generate_task(
        self,
        domain: str,
        difficulty_hint: str | None = None,
        blueprint_hint: dict[str, Any] | None = None,
        tool_menu: list[dict[str, Any]] | None = None,
    ) -> dict[str, Any]:
        """Generate a task using LLM.

        Args:
            domain: Task domain (e.g., "restaurant", "travel")
            difficulty_hint: Optional difficulty hint
            blueprint_hint: Optional blueprint to guide generation
            tool_menu: Available tools for the task

        Returns:
            Generated task with prompt and metadata
        """
        if self.use_tools and tool_menu:
            return self._build_structured_tool_task(domain, blueprint_hint, tool_menu)

        # Build prompt
        prompt = self._build_generation_prompt(domain, difficulty_hint, blueprint_hint, tool_menu)

        # Call LLM (placeholder - would use actual API)
        response = self._call_llm(prompt)

        # Parse response
        task = self._parse_task_response(response, domain, tool_menu)

        return task

    def _build_generation_prompt(
        self,
        domain: str,
        difficulty_hint: str | None,
        blueprint_hint: dict[str, Any] | None,
        tool_menu: list[dict[str, Any]] | None,
    ) -> str:
        """Build generation prompt with optional blueprint conditioning."""
        if self.use_tools and tool_menu:
            prompt = f"Generate a {domain} task that requires using the following tools:\n\n"
            prompt += "Available tools:\n"
            for tool in tool_menu:
                prompt += f"- {tool['name']}: {tool['description']}\n"
                params = tool.get('parameters', {})
                if params:
                    prompt += f"  Parameters: {', '.join(params.keys())}\n"

            # Blueprint conditioning (soft prompt approach)
            if blueprint_hint:
                prompt += f"\nTask requirements:\n"
                if "call_depth" in blueprint_hint:
                    prompt += f"- Call depth: {blueprint_hint['call_depth']}\n"
                if "constraint_count" in blueprint_hint:
                    prompt += f"- Number of constraints: {blueprint_hint['constraint_count']}\n"
                if "context_type" in blueprint_hint:
                    prompt += f"- Complexity: {blueprint_hint['context_type']}\n"

            prompt += "\nGenerate a task that:\n"
            prompt += "1. Clearly states what needs to be done\n"
            prompt += "2. Requires calling 1-3 tools to complete\n"
            prompt += "3. Has a verifiable outcome\n"
            prompt += "\nTask description:"
        else:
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
        if self.backend == "hf_local_base":
            if self.runtime is None:
                self.runtime = get_local_runtime(model_path=self.local_model_path)
            return self.runtime.generate(
                prompt,
                temperature=self.temperature,
                max_new_tokens=384,
                use_adapter=False,
            )
        return call_openai_api(
            prompt=prompt,
            model=self.model,
            temperature=self.temperature,
        )

    def bind_runtime(self, runtime) -> None:
        self.runtime = runtime

    def _parse_task_response(self, response: str, domain: str = "restaurant", tool_menu: list[dict[str, Any]] | None = None) -> dict[str, Any]:
        """Parse LLM response into task."""
        return {
            "task_id": f"gen_{hash(response) % 10000}",
            "prompt": response,
            "domain": domain,
            "source": "llm_generator",
            "tool_menu": tool_menu or [],
        }

    def _build_structured_tool_task(
        self,
        domain: str,
        blueprint_hint: dict[str, Any] | None,
        tool_menu: list[dict[str, Any]],
    ) -> dict[str, Any]:
        if domain == "restaurant":
            cuisine = self._rng.choice(["Italian", "Japanese", "Indian", "Mexican"])
            location = self._rng.choice(["NYC", "Seattle", "Austin", "Boston"])
            date = self._rng.choice(["2026-05-01", "2026-05-02", "2026-05-03"])
            time = self._rng.choice(["18:30", "19:00", "20:00"])
            party_size = self._rng.choice([2, 3, 4, 5, 6])
            must_check_menu = bool(blueprint_hint and blueprint_hint.get("constraint_count", 0) >= 2)
            prompt = (
                f"Find a {cuisine} restaurant in {location}, verify availability for {party_size} people on "
                f"{date} at {time}, and complete the booking."
            )
            if must_check_menu:
                prompt += " You must inspect the restaurant menu before booking."
            oracle_spec = {
                "domain": domain,
                "required_calls": ["search_restaurants", "check_availability", "book_table"],
                "optional_calls": ["get_menu"] if must_check_menu else [],
                "required_params": {
                    "search_restaurants": {"cuisine": cuisine, "location": location},
                    "check_availability": {"date": date, "time": time, "party_size": party_size},
                    "book_table": {"date": date, "time": time, "party_size": party_size},
                },
                "must_check_menu": must_check_menu,
            }
        elif domain == "travel":
            origin = self._rng.choice(["SFO", "SEA", "BOS"])
            destination = self._rng.choice(["JFK", "LAX", "ORD"])
            date = self._rng.choice(["2026-06-01", "2026-06-02"])
            prompt = f"Search for a flight from {origin} to {destination} on {date} and book the best option."
            oracle_spec = {
                "domain": domain,
                "required_calls": ["search_flights", "book_flight"],
                "optional_calls": ["get_weather"],
                "required_params": {
                    "search_flights": {"origin": origin, "destination": destination, "date": date},
                },
            }
        else:
            prompt = f"Use the available tools to complete the {domain} task."
            oracle_spec = {"domain": domain, "required_calls": [tool_menu[0]["name"]], "optional_calls": [], "required_params": {}}

        return {
            "task_id": f"gen_{hash(prompt) % 10000}",
            "prompt": prompt,
            "domain": domain,
            "source": "llm_generator",
            "tool_menu": tool_menu,
            "oracle_spec": oracle_spec,
        }
