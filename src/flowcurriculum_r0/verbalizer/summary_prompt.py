from __future__ import annotations

from flowcurriculum_r0.schemas import TaskBlueprint


def blueprint_to_summary_prompt(blueprint: TaskBlueprint) -> str:
    return (
        f"Generate a {blueprint.domain} tool-use task with menu_size={blueprint.menu_size}, "
        f"call_depth={blueprint.call_depth}, constraint_count={blueprint.constraint_count}, "
        f"semantic_fragility={blueprint.semantic_fragility:.2f}, "
        f"repairability={blueprint.repairability:.2f}."
    )
