from flowcurriculum_r0.schemas import TaskBlueprint
from flowcurriculum_r0.verbalizer import create_task_prompt, verbalize_blueprint


def test_verbalize_blueprint_simple():
    blueprint = TaskBlueprint(
        task_id="test-001",
        round_id=1,
        domain="travel",
        context_type="synthetic",
        menu_size=3,
        gold_call_count=1,
        call_depth=1,
        dependency_density=0.0,
        cross_tool_coupling=0.0,
        parameter_graph_width=1,
        query_length=10,
        constraint_count=0,
        lexical_specificity=0.5,
        ambiguity_indicator=0.0,
        grounding_score=1.0,
        parser_robustness=1.0,
        semantic_fragility=0.0,
        repairability=1.0,
    )
    result = verbalize_blueprint(blueprint)
    assert "travel" in result.lower()
    assert isinstance(result, str)


def test_verbalize_blueprint_complex():
    blueprint = TaskBlueprint(
        task_id="test-002",
        round_id=2,
        domain="finance",
        context_type="synthetic",
        menu_size=5,
        gold_call_count=3,
        call_depth=3,
        dependency_density=0.5,
        cross_tool_coupling=0.3,
        parameter_graph_width=2,
        query_length=20,
        constraint_count=2,
        lexical_specificity=0.7,
        ambiguity_indicator=0.2,
        grounding_score=0.8,
        parser_robustness=0.9,
        semantic_fragility=0.1,
        repairability=0.9,
    )
    result = verbalize_blueprint(blueprint)
    assert "finance" in result.lower() or "financial" in result.lower()
    assert "3 steps" in result or "verify" in result
    assert "5" in result
    assert "2 constraints" in result


def test_create_task_prompt():
    blueprint = TaskBlueprint(
        task_id="test-003",
        round_id=3,
        domain="calendar",
        context_type="synthetic",
        menu_size=4,
        gold_call_count=2,
        call_depth=2,
        dependency_density=0.3,
        cross_tool_coupling=0.2,
        parameter_graph_width=1,
        query_length=15,
        constraint_count=1,
        lexical_specificity=0.6,
        ambiguity_indicator=0.1,
        grounding_score=0.9,
        parser_robustness=0.95,
        semantic_fragility=0.05,
        repairability=0.95,
    )
    prompt = create_task_prompt(blueprint, round_id=3)
    assert prompt.prompt
    assert prompt.blueprint == blueprint
    assert prompt.metadata["round_id"] == 3
    assert prompt.metadata["domain"] == "calendar"
