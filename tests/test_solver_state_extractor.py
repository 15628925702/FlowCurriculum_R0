"""Tests for solver state extractor."""
from flowcurriculum_r0.buffer import TaskBuffer
from flowcurriculum_r0.flow.solver_state_extractor import extract_solver_state
from flowcurriculum_r0.schemas import TaskRecord, TaskExecutionRecord, TaskBlueprint, TaskSpec, ErrorType


def test_extract_solver_state_basic(tmp_path):
    """Test basic solver state extraction."""
    buffer = TaskBuffer(tmp_path / "buffer")

    # Add tasks and executions
    tasks = [
        TaskRecord(
            task_id=f"t{i}", round_id=1, query="test", tool_menu=[], gold_calls=[],
            spec=TaskSpec(domain="travel")
        )
        for i in range(5)
    ]
    executions = [
        TaskExecutionRecord(
            task_id=f"t{i}", round_id=1, solver_id="solver-v0",
            success=i < 3, reward=1.0 if i < 3 else 0.0,
            error_type=ErrorType.NONE if i < 3 else ErrorType.GROUNDING
        )
        for i in range(5)
    ]
    blueprints = [
        TaskBlueprint(
            task_id=f"t{i}", round_id=1, domain="travel", context_type="synthetic",
            menu_size=4, gold_call_count=2, call_depth=1, dependency_density=0.5,
            cross_tool_coupling=0.3, parameter_graph_width=2, query_length=50,
            constraint_count=1, lexical_specificity=0.7, ambiguity_indicator=0.2,
            grounding_score=0.9, parser_robustness=0.8, semantic_fragility=0.3,
            repairability=0.7
        )
        for i in range(5)
    ]

    buffer.append_tasks(tasks)
    buffer.append_executions(executions)
    buffer.append_blueprints(blueprints)

    state = extract_solver_state(buffer, round_id=1)

    assert state.solver_id == "solver-v0"
    assert state.round_id == 1
    assert state.overall_accuracy == 0.6  # 3/5
    assert state.recent_success_rate == 0.6
    assert "grounding" in state.error_counts
    assert "travel" in state.domain_accuracy


def test_extract_solver_state_multi_round(tmp_path):
    """Test solver state extraction across multiple rounds."""
    buffer = TaskBuffer(tmp_path / "buffer")

    # Round 1: 50% accuracy
    tasks_r1 = [
        TaskRecord(
            task_id=f"t1_{i}", round_id=1, query="test", tool_menu=[], gold_calls=[],
            spec=TaskSpec(domain="travel")
        )
        for i in range(4)
    ]
    execs_r1 = [
        TaskExecutionRecord(
            task_id=f"t1_{i}", round_id=1, solver_id="solver-v0",
            success=i < 2, reward=1.0 if i < 2 else 0.0
        )
        for i in range(4)
    ]

    # Round 2: 75% accuracy
    tasks_r2 = [
        TaskRecord(
            task_id=f"t2_{i}", round_id=2, query="test", tool_menu=[], gold_calls=[],
            spec=TaskSpec(domain="travel")
        )
        for i in range(4)
    ]
    execs_r2 = [
        TaskExecutionRecord(
            task_id=f"t2_{i}", round_id=2, solver_id="solver-v0",
            success=i < 3, reward=1.0 if i < 3 else 0.0
        )
        for i in range(4)
    ]

    buffer.append_tasks(tasks_r1 + tasks_r2)
    buffer.append_executions(execs_r1 + execs_r2)

    state = extract_solver_state(buffer, round_id=2, lookback_rounds=2)

    assert state.overall_accuracy == 0.75  # 3/4 in round 2
    assert state.improvement_rate == 0.25  # 0.75 - 0.50
    assert state.recent_success_rate == 0.625  # (2+3)/8 last 2 rounds


def test_extract_solver_state_empty(tmp_path):
    """Test solver state extraction with no data."""
    buffer = TaskBuffer(tmp_path / "buffer")

    state = extract_solver_state(buffer, round_id=1)

    assert state.overall_accuracy == 0.0
    assert state.recent_success_rate == 0.0
    assert len(state.error_counts) == 0
