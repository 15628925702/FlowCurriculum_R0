from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from flowcurriculum_r0.schemas import (
    ErrorType,
    TaskExecutionRecord,
    TaskRecord,
    TaskSpec,
    ToolCall,
    ToolSpec,
)

DEFAULT_DOMAINS = ("travel", "finance", "calendar")
DEFAULT_TOOL_NAMES = ("search", "calculate", "lookup")
DEFAULT_MENU_SIZE = 3
DEFAULT_MAX_CALL_DEPTH = 2
DEFAULT_MULTI_CALL_EVERY = 5
DEFAULT_CONSTRAINT_DENSITY = 0.0
DEFAULT_AMBIGUITY_EVERY = 0
DEFAULT_VARIANT_COUNT = 1


@dataclass(frozen=True, slots=True)
class BaselineGenerationConfig:
    domains: tuple[str, ...] = DEFAULT_DOMAINS
    tool_names: tuple[str, ...] = DEFAULT_TOOL_NAMES
    menu_size: int = DEFAULT_MENU_SIZE
    max_call_depth: int = DEFAULT_MAX_CALL_DEPTH
    multi_call_every: int = DEFAULT_MULTI_CALL_EVERY
    constraint_density: float = DEFAULT_CONSTRAINT_DENSITY
    ambiguity_every: int = DEFAULT_AMBIGUITY_EVERY
    variant_count: int = DEFAULT_VARIANT_COUNT
    random_seed: int | None = None
    success_rate: float = 1.0
    error_distribution: dict[str, float] | None = None

    @classmethod
    def from_dict(cls, data: dict[str, Any] | None) -> "BaselineGenerationConfig":
        if not data:
            return cls()
        domains = tuple(str(item) for item in data.get("domains", DEFAULT_DOMAINS))
        tool_names = tuple(str(item) for item in data.get("tool_names", DEFAULT_TOOL_NAMES))
        if not domains:
            raise ValueError("baseline_generation.domains must not be empty")
        if not tool_names:
            raise ValueError("baseline_generation.tool_names must not be empty")
        menu_size = int(data.get("menu_size", min(len(tool_names), DEFAULT_MENU_SIZE)))
        if menu_size <= 0:
            raise ValueError("baseline_generation.menu_size must be positive")
        return cls(
            domains=domains,
            tool_names=tool_names,
            menu_size=min(menu_size, len(tool_names)),
            max_call_depth=max(1, int(data.get("max_call_depth", DEFAULT_MAX_CALL_DEPTH))),
            multi_call_every=max(1, int(data.get("multi_call_every", DEFAULT_MULTI_CALL_EVERY))),
            constraint_density=max(
                0.0,
                float(data.get("constraint_density", DEFAULT_CONSTRAINT_DENSITY)),
            ),
            ambiguity_every=max(0, int(data.get("ambiguity_every", DEFAULT_AMBIGUITY_EVERY))),
            variant_count=max(1, int(data.get("variant_count", DEFAULT_VARIANT_COUNT))),
            random_seed=int(data["random_seed"]) if "random_seed" in data else None,
            success_rate=max(0.0, min(1.0, float(data.get("success_rate", 1.0)))),
            error_distribution=data.get("error_distribution"),
        )


def run_baseline_round(
    round_id: int,
    task_count: int,
    generation_config: BaselineGenerationConfig | dict[str, Any] | None = None,
) -> tuple[list[TaskRecord], list[TaskExecutionRecord]]:
    import random
    config = _coerce_generation_config(generation_config)
    if config.random_seed is not None:
        random.seed(config.random_seed + round_id)
    tasks = [_make_task(round_id, idx, config) for idx in range(task_count)]
    executions = [_solve_task(task, config) for task in tasks]
    return tasks, executions


def _coerce_generation_config(
    generation_config: BaselineGenerationConfig | dict[str, Any] | None,
) -> BaselineGenerationConfig:
    if isinstance(generation_config, BaselineGenerationConfig):
        return generation_config
    return BaselineGenerationConfig.from_dict(generation_config)


def _make_task(round_id: int, idx: int, config: BaselineGenerationConfig) -> TaskRecord:
    import random
    if config.random_seed is not None:
        domain_idx = random.randint(0, len(config.domains) - 1)
        domain = config.domains[domain_idx]
    else:
        domain = config.domains[idx % len(config.domains)]
    variant = idx % config.variant_count
    menu = _make_tool_menu(config)
    primary_tool = _primary_tool_for_domain(domain, menu)
    gold = [_make_tool_call(primary_tool, domain, idx, round_id)]
    query = _make_query(domain, primary_tool.name, idx, variant)

    if _should_add_multi_call(idx, config):
        depth = min(config.max_call_depth, config.menu_size)
        for step in range(1, depth):
            next_tool = _cross_check_tool(menu, idx, step)
            gold.append(_make_tool_call(next_tool, domain, idx + step, round_id))
        query = f"{query} Then cross-check the result using the structured record."

    query = _apply_constraints(query, idx, config)
    if config.ambiguity_every and idx % config.ambiguity_every == 0:
        query = f"{query} Resolve the possibly ambiguous field before answering."

    return TaskRecord(
        task_id=f"base-r{round_id}-{idx:04d}",
        round_id=round_id,
        query=query,
        tool_menu=menu,
        gold_calls=gold,
        spec=TaskSpec(
            domain=domain,
            context_type="synthetic",
            source="baseline",
            metadata={
                "variant": variant,
                "generation": {
                    "menu_size": config.menu_size,
                    "max_call_depth": config.max_call_depth,
                    "constraint_density": config.constraint_density,
                },
            },
        ),
    )


def _make_tool_menu(config: BaselineGenerationConfig) -> list[ToolSpec]:
    return [_tool_spec(name) for name in config.tool_names[: config.menu_size]]


def _tool_spec(name: str) -> ToolSpec:
    parameters = {
        "search": {"query": "string"},
        "calculate": {"expr": "string"},
        "lookup": {"key": "string"},
        "filter": {"field": "string", "value": "string"},
        "rank": {"key": "string", "limit": "integer"},
        "summarize": {"document": "string"},
        "compare": {"left": "string", "right": "string"},
        "convert": {"value": "string", "unit": "string"},
    }
    descriptions = {
        "search": "Search for facts",
        "calculate": "Compute numeric results",
        "lookup": "Lookup structured records",
        "filter": "Filter records by a field",
        "rank": "Rank candidate records",
        "summarize": "Summarize a retrieved record",
        "compare": "Compare two structured values",
        "convert": "Convert a value into a target unit",
    }
    return ToolSpec(
        name=name,
        description=descriptions.get(name, f"Use the {name} tool"),
        parameters=parameters.get(name, {"input": "string"}),
    )


def _primary_tool_for_domain(domain: str, menu: list[ToolSpec]) -> ToolSpec:
    preferred = {
        "travel": "search",
        "finance": "calculate",
        "calendar": "lookup",
        "shopping": "filter",
        "health": "lookup",
        "logistics": "rank",
        "research": "summarize",
    }.get(domain, menu[0].name)
    for tool in menu:
        if tool.name == preferred:
            return tool
    return menu[0]


def _cross_check_tool(menu: list[ToolSpec], idx: int, step: int) -> ToolSpec:
    if step == 1:
        for tool in menu:
            if tool.name == "lookup":
                return tool
    return menu[(idx + step) % len(menu)]


def _make_tool_call(tool: ToolSpec, domain: str, idx: int, round_id: int) -> ToolCall:
    if tool.name == "calculate":
        arguments: dict[str, Any] = {"expr": f"{idx}+{round_id}"}
    elif tool.name == "search":
        arguments = {"query": f"{domain} item {idx}"}
    elif tool.name == "lookup":
        arguments = {"key": f"{domain}-{idx}"}
    elif tool.name == "filter":
        arguments = {"field": "domain", "value": domain}
    elif tool.name == "rank":
        arguments = {"key": f"{domain}-{idx}", "limit": 3}
    elif tool.name == "summarize":
        arguments = {"document": f"{domain}-doc-{idx}"}
    elif tool.name == "compare":
        arguments = {"left": f"{domain}-{idx}", "right": f"{domain}-{idx + 1}"}
    elif tool.name == "convert":
        arguments = {"value": str(idx + round_id), "unit": "standard"}
    else:
        arguments = {"input": f"{domain}-{idx}"}
    return ToolCall(name=tool.name, arguments=arguments)


def _make_query(domain: str, tool_name: str, idx: int, variant: int) -> str:
    if domain == "finance":
        base = f"Exactly compute the synthetic finance value for item {idx}."
    elif domain == "calendar":
        base = f"Find the calendar event for item {idx} before the deadline."
    elif domain == "travel":
        base = f"Search the travel record for item {idx}."
    else:
        base = f"Use {tool_name} to resolve the synthetic {domain} request for item {idx}."
    if variant == 1:
        return f"{base} Only use grounded tool evidence."
    if variant == 2:
        return f"{base} Return the result after comparing the candidate record."
    return base


def _should_add_multi_call(idx: int, config: BaselineGenerationConfig) -> bool:
    return config.max_call_depth > 1 and idx % config.multi_call_every == 0


def _apply_constraints(query: str, idx: int, config: BaselineGenerationConfig) -> str:
    extra_constraints = int(config.constraint_density)
    if config.constraint_density > extra_constraints and idx % 2 == 0:
        extra_constraints += 1
    clauses = [
        "Use only available tools.",
        "Check at least one structured field.",
        "Keep the final answer before the synthetic deadline.",
    ]
    for clause in clauses[:extra_constraints]:
        query = f"{query} {clause}"
    return query


def _solve_task(task: TaskRecord, config: BaselineGenerationConfig) -> TaskExecutionRecord:
    import random
    call_depth = len(task.gold_calls)

    if config.success_rate < 1.0:
        success = random.random() < config.success_rate
    else:
        success = _synthetic_success(task.spec.domain, task.round_id, call_depth, len(task.tool_menu))

    error_type = _error_type(task, success, config.error_distribution)
    return TaskExecutionRecord(
        task_id=task.task_id,
        round_id=task.round_id,
        solver_id="solver-smoke-v0",
        success=success,
        reward=1.0 if success else 0.0,
        error_type=error_type,
        steps=len(task.gold_calls),
        trace=[{"gold_tool": call.name} for call in task.gold_calls],
    )


def _synthetic_success(domain: str, round_id: int, call_depth: int, menu_size: int) -> bool:
    if call_depth > 1 and round_id < 3:
        return False
    if call_depth > 2 and round_id < 4:
        return False
    if menu_size > 4 and round_id < 2:
        return False
    if domain == "calendar" and round_id < 2:
        return False
    if domain in {"logistics", "research"} and round_id < 3:
        return False
    return True


def _error_type(task: TaskRecord, success: bool, error_distribution: dict[str, float] | None) -> ErrorType:
    import random
    if success:
        return ErrorType.NONE

    if error_distribution:
        error_types = list(error_distribution.keys())
        weights = list(error_distribution.values())
        chosen = random.choices(error_types, weights=weights, k=1)[0]
        return ErrorType[chosen.upper()]

    if len(task.tool_menu) > 4:
        return ErrorType.STRUCTURAL
    if "possibly ambiguous" in task.query:
        return ErrorType.SEMANTIC
    return ErrorType.GROUNDING
