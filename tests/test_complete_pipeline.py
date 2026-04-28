from __future__ import annotations

import torch

from flowcurriculum_r0.baseline.llm_api import _placeholder_response
from flowcurriculum_r0.baseline.llm_solver import LLMSolver
from flowcurriculum_r0.baseline.flowcurriculum_complete import _deduplicate_task
from flowcurriculum_r0.trainer.grpo_trainer import GRPOTrainer
from flowcurriculum_r0.curriculum.blueprint_encoder import BlueprintEncoder
from flowcurriculum_r0.curriculum.difficulty_scorer import DifficultyScorer
from flowcurriculum_r0.curriculum.flow_model import ConditionalFlowModel
from flowcurriculum_r0.curriculum.flow_sampler import FlowCurriculumSampler
from flowcurriculum_r0.curriculum.pool_manager import CurriculumPoolManager
from flowcurriculum_r0.tools.parser import parse_tool_calls


def test_placeholder_solver_returns_valid_tool_calls() -> None:
    prompt = """Task: Reserve a restaurant

Available tools:
- search_restaurants: Search for restaurants
  Parameters: cuisine, location, max_results
- check_availability: Check availability
  Parameters: restaurant_id, date, time, party_size
- book_table: Book a table
  Parameters: restaurant_id, date, time, party_size

IMPORTANT: You MUST use the tools to solve this task.
Output format (required):
<tool>tool_name(param1="value1")</tool>
"""
    response = _placeholder_response(prompt)
    calls = parse_tool_calls(response)
    assert len(calls) >= 2
    assert calls[0]["api"] == "search_restaurants"


def test_flow_sampler_uses_reference_blueprints_for_decoding() -> None:
    encoder = BlueprintEncoder(latent_dim=16)
    scorer = DifficultyScorer(latent_dim=16, state_dim=8, hidden_dim=16)
    flow_model = ConditionalFlowModel(latent_dim=16, state_dim=8, hidden_dim=16)
    pool_manager = CurriculumPoolManager()
    sampler = FlowCurriculumSampler(encoder, scorer, flow_model, pool_manager)

    blueprints = [
        {
            "task_id": "bp-1",
            "round_id": 1,
            "domain": "restaurant",
            "context_type": "synthetic",
            "menu_size": 4,
            "gold_call_count": 2,
            "call_depth": 2,
            "dependency_density": 0.25,
            "cross_tool_coupling": 0.5,
            "parameter_graph_width": 2,
            "query_length": 12,
            "constraint_count": 2,
            "lexical_specificity": 0.8,
            "ambiguity_indicator": 0.0,
            "grounding_score": 1.0,
            "parser_robustness": 1.0,
            "semantic_fragility": 0.2,
            "repairability": 0.8,
        },
        {
            "task_id": "bp-2",
            "round_id": 1,
            "domain": "travel",
            "context_type": "synthetic",
            "menu_size": 5,
            "gold_call_count": 3,
            "call_depth": 3,
            "dependency_density": 0.4,
            "cross_tool_coupling": 0.7,
            "parameter_graph_width": 3,
            "query_length": 20,
            "constraint_count": 3,
            "lexical_specificity": 0.7,
            "ambiguity_indicator": 0.1,
            "grounding_score": 0.9,
            "parser_robustness": 0.9,
            "semantic_fragility": 0.3,
            "repairability": 0.7,
        },
    ]
    latents = torch.tensor(encoder.batch_encode(blueprints), dtype=torch.float32)
    sampler.set_reference_blueprints(blueprints, latents)

    decoded = sampler.latent_to_blueprint(latents[1])
    assert decoded["domain"] == "travel"
    assert decoded["call_depth"] == 3


def test_solver_exposes_adapter_reload_only_for_local_backend() -> None:
    solver = LLMSolver(backend="api")
    try:
        solver.reload_adapter("/tmp/adapter")
    except RuntimeError as exc:
        assert "hf_local_adapter" in str(exc)
    else:
        raise AssertionError("Expected reload_adapter guard for api backend")


def test_solver_accepts_temperature_override() -> None:
    solver = LLMSolver(backend="api", temperature=0.0)
    result = solver.solve_task("simple task", temperature_override=0.5)
    assert "output" in result


def test_grpo_lightweight_backend_returns_checkpoint_path(tmp_path) -> None:
    trainer = GRPOTrainer(prefer_pytorch=False)
    result = trainer.train(
        tasks=[{"task_id": "t1", "query": "test"}],
        executions=[{"task_id": "t1", "reward": 1.0}],
        output_dir=tmp_path,
    )
    assert "checkpoint_path" in result
    assert result["backend"] == "lightweight"


def test_group_relative_advantage_prefers_multi_sample_task_groups() -> None:
    trainer = GRPOTrainer(prefer_pytorch=False)
    task_groups = {
        "t1": [{"reward": 1.0}, {"reward": 0.0}],
        "t2": [{"reward": 0.2}, {"reward": 0.2}],
    }
    advantages = trainer._compute_advantages(task_groups)
    assert advantages["t1"] > 0
    assert advantages["t2"] == 0


def test_deduplicate_task_appends_variant_suffix() -> None:
    seen = set()
    task1 = {"prompt": "Do the thing."}
    task2 = {"prompt": "Do the thing."}
    out1 = _deduplicate_task(task1, seen)
    out2 = _deduplicate_task(task2, seen)
    assert out1["prompt"] == "Do the thing."
    assert out2["prompt"].startswith("Do the thing.")
    assert out2["prompt"] != out1["prompt"]
