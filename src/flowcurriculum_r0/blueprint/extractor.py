from __future__ import annotations

import re

from flowcurriculum_r0.schemas import TaskBlueprint, TaskRecord

AMBIGUITY_TERMS = {"maybe", "possibly", "roughly", "about", "approximately", "maybe"}
CONSTRAINT_TERMS = {"must", "only", "exactly", "at least", "at most", "before", "after"}


def extract_blueprint(task: TaskRecord) -> TaskBlueprint:
    query = task.query.strip()
    query_tokens = re.findall(r"[A-Za-z0-9_]+", query.lower())
    tool_names = {tool.name for tool in task.tool_menu}
    gold_names = [call.name for call in task.gold_calls]
    unique_gold = set(gold_names)

    menu_size = len(task.tool_menu)
    gold_call_count = len(task.gold_calls)
    call_depth = gold_call_count
    dependency_density = _safe_ratio(max(gold_call_count - 1, 0), max(menu_size, 1))
    cross_tool_coupling = _safe_ratio(len(unique_gold), max(gold_call_count, 1))
    parameter_graph_width = max((len(call.arguments) for call in task.gold_calls), default=0)
    constraint_count = sum(1 for term in CONSTRAINT_TERMS if term in query.lower())
    lexical_specificity = _safe_ratio(len(set(query_tokens)), max(len(query_tokens), 1))
    ambiguity_indicator = 1.0 if any(term in query.lower() for term in AMBIGUITY_TERMS) else 0.0
    grounding_score = _safe_ratio(sum(1 for name in gold_names if name in tool_names), max(gold_call_count, 1))
    parser_robustness = 1.0 if task.gold_calls and all(call.name for call in task.gold_calls) else 0.0
    semantic_fragility = min(1.0, ambiguity_indicator + 0.1 * constraint_count)
    repairability = max(0.0, min(1.0, parser_robustness - 0.5 * ambiguity_indicator))

    return TaskBlueprint(
        task_id=task.task_id,
        round_id=task.round_id,
        domain=task.spec.domain,
        context_type=task.spec.context_type,
        menu_size=menu_size,
        gold_call_count=gold_call_count,
        call_depth=call_depth,
        dependency_density=dependency_density,
        cross_tool_coupling=cross_tool_coupling,
        parameter_graph_width=parameter_graph_width,
        query_length=len(query_tokens),
        constraint_count=constraint_count,
        lexical_specificity=lexical_specificity,
        ambiguity_indicator=ambiguity_indicator,
        grounding_score=grounding_score,
        parser_robustness=parser_robustness,
        semantic_fragility=semantic_fragility,
        repairability=repairability,
    )


def _safe_ratio(numerator: float, denominator: float) -> float:
    if denominator == 0:
        return 0.0
    return numerator / denominator
