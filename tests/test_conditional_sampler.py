"""Tests for conditional flow sampler integration."""
from flowcurriculum_r0.flow.conditional_velocity import ConditionalVelocityField
from flowcurriculum_r0.flow.sampler import integrate_flow_guided_latent, sample_flow_guided_blueprints
from flowcurriculum_r0.schemas import TaskBlueprint
from flowcurriculum_r0.schemas.solver_state import SolverState


def test_integrate_with_conditional_field():
    """Test integration with conditional velocity field."""
    field = ConditionalVelocityField(latent_dim=128, hidden_dim=64, state_dim=7)
    blueprint = TaskBlueprint(
        task_id="test-001",
        round_id=1,
        domain="travel",
        context_type="simple",
        menu_size=5,
        gold_call_count=3,
        call_depth=2,
        dependency_density=0.5,
        cross_tool_coupling=0.3,
        parameter_graph_width=4,
        query_length=50,
        constraint_count=2,
        lexical_specificity=0.7,
        ambiguity_indicator=0.2,
        grounding_score=0.8,
        parser_robustness=0.9,
        semantic_fragility=0.1,
        repairability=0.85,
    )
    h_t = SolverState(
        solver_id="solver-v1",
        round_id=1,
        overall_accuracy=0.75,
        recent_success_rate=0.8,
        error_counts={"grounding": 2, "none": 8},
        domain_accuracy={"travel": 0.8},
        depth_accuracy={"1": 0.9, "2": 0.6},
        improvement_rate=0.15,
        saturation_indicator=0.3,
    )

    path = integrate_flow_guided_latent(blueprint, field, step_size=0.5, integration_steps=2, solver_state=h_t)

    assert len(path) == 3
    assert all(len(latent) == 128 for latent in path)


def test_sample_with_conditional_field():
    """Test sampling with conditional velocity field."""
    field = ConditionalVelocityField(latent_dim=128, hidden_dim=64, state_dim=7)
    source_pool = [
        (TaskBlueprint(
            task_id="src-001",
            round_id=1,
            domain="travel",
            context_type="simple",
            menu_size=3,
            gold_call_count=2,
            call_depth=1,
            dependency_density=0.3,
            cross_tool_coupling=0.2,
            parameter_graph_width=3,
            query_length=30,
            constraint_count=1,
            lexical_specificity=0.6,
            ambiguity_indicator=0.3,
            grounding_score=0.7,
            parser_robustness=0.8,
            semantic_fragility=0.2,
            repairability=0.75,
        ), 0.5)
    ]
    frontier_pool = [
        (TaskBlueprint(
            task_id="frontier-001",
            round_id=1,
            domain="travel",
            context_type="simple",
            menu_size=5,
            gold_call_count=3,
            call_depth=2,
            dependency_density=0.5,
            cross_tool_coupling=0.3,
            parameter_graph_width=4,
            query_length=50,
            constraint_count=2,
            lexical_specificity=0.7,
            ambiguity_indicator=0.2,
            grounding_score=0.8,
            parser_robustness=0.9,
            semantic_fragility=0.1,
            repairability=0.85,
        ), 0.8)
    ]
    h_t = SolverState(
        solver_id="solver-v1",
        round_id=2,
        overall_accuracy=0.75,
        recent_success_rate=0.8,
        error_counts={"grounding": 2, "none": 8},
        domain_accuracy={"travel": 0.8},
        depth_accuracy={"1": 0.9, "2": 0.6},
        improvement_rate=0.15,
        saturation_indicator=0.3,
    )

    samples = sample_flow_guided_blueprints(
        source_pool, frontier_pool, field, count=2, round_id=2, solver_state=h_t
    )

    assert len(samples) == 2
    assert all(s.round_id == 2 for s in samples)
    assert all(s.task_id.startswith("flow-guided-r2-") for s in samples)
