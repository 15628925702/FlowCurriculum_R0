from __future__ import annotations

from dataclasses import dataclass

from flowcurriculum_r0.schemas import TaskBlueprint


@dataclass(frozen=True, slots=True)
class TaskPrompt:
    prompt: str
    blueprint: TaskBlueprint
    metadata: dict[str, str | int | float]


def verbalize_blueprint(blueprint: TaskBlueprint) -> str:
    """Convert blueprint to natural language task description."""
    domain = blueprint.domain
    call_depth = blueprint.call_depth
    menu_size = blueprint.menu_size

    domain_templates = {
        "travel": "Find travel information",
        "finance": "Calculate financial metrics",
        "calendar": "Look up calendar events",
        "shopping": "Search for products",
        "health": "Retrieve health records",
        "logistics": "Track shipment status",
    }

    base = domain_templates.get(domain, f"Perform {domain} task")

    if call_depth > 1:
        base += f" and verify the result using {call_depth} steps"

    if menu_size > 4:
        base += f" from {menu_size} available tools"

    if blueprint.constraint_count > 0:
        base += f" with {blueprint.constraint_count} constraints"

    return base + "."


def create_task_prompt(blueprint: TaskBlueprint, round_id: int) -> TaskPrompt:
    """Create a task prompt from blueprint for Generator."""
    prompt = verbalize_blueprint(blueprint)

    metadata = {
        "round_id": round_id,
        "domain": blueprint.domain,
        "call_depth": blueprint.call_depth,
        "menu_size": blueprint.menu_size,
        "constraint_count": blueprint.constraint_count,
    }

    return TaskPrompt(prompt=prompt, blueprint=blueprint, metadata=metadata)
