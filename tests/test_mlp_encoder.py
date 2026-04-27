"""Tests for MLPBlueprintEncoder."""
import tempfile
from pathlib import Path

from flowcurriculum_r0.blueprint.mlp_encoder import MLPBlueprintEncoder
from flowcurriculum_r0.schemas.blueprint import TaskBlueprint


def test_mlp_encoder_basic():
    """Test basic encoding."""
    encoder = MLPBlueprintEncoder(latent_dim=128, embed_dim=16, hidden_dim=64)

    blueprints = [
        TaskBlueprint(
            task_id="t1", round_id=1, domain="travel", context_type="synthetic",
            menu_size=4, gold_call_count=2, call_depth=1, dependency_density=0.5,
            cross_tool_coupling=0.3, parameter_graph_width=2, query_length=50,
            constraint_count=1, lexical_specificity=0.7, ambiguity_indicator=0.2,
            grounding_score=0.9, parser_robustness=0.8, semantic_fragility=0.3,
            repairability=0.7
        ),
        TaskBlueprint(
            task_id="t2", round_id=1, domain="calendar", context_type="synthetic",
            menu_size=3, gold_call_count=1, call_depth=2, dependency_density=0.4,
            cross_tool_coupling=0.2, parameter_graph_width=1, query_length=40,
            constraint_count=2, lexical_specificity=0.6, ambiguity_indicator=0.3,
            grounding_score=0.85, parser_robustness=0.75, semantic_fragility=0.4,
            repairability=0.6
        ),
    ]

    encoder.fit_vocab(blueprints)
    latent = encoder.encode(blueprints[0])

    assert len(latent) == 128
    assert all(isinstance(x, float) for x in latent)


def test_mlp_encoder_batch():
    """Test batch encoding."""
    encoder = MLPBlueprintEncoder(latent_dim=128)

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

    encoder.fit_vocab(blueprints)
    latents = encoder.encode_many(blueprints)

    assert len(latents) == 5
    assert all(len(z) == 128 for z in latents)


def test_mlp_encoder_save_load():
    """Test checkpoint save/load."""
    encoder = MLPBlueprintEncoder(latent_dim=128, embed_dim=16, hidden_dim=64)

    blueprints = [
        TaskBlueprint(
            task_id="t1", round_id=1, domain="travel", context_type="synthetic",
            menu_size=4, gold_call_count=2, call_depth=1, dependency_density=0.5,
            cross_tool_coupling=0.3, parameter_graph_width=2, query_length=50,
            constraint_count=1, lexical_specificity=0.7, ambiguity_indicator=0.2,
            grounding_score=0.9, parser_robustness=0.8, semantic_fragility=0.3,
            repairability=0.7
        ),
    ]

    encoder.fit_vocab(blueprints)
    latent_before = encoder.encode(blueprints[0])

    with tempfile.TemporaryDirectory() as tmpdir:
        path = Path(tmpdir) / "encoder.json"
        encoder.save(path)

        loaded = MLPBlueprintEncoder.load(path)
        latent_after = loaded.encode(blueprints[0])

    assert latent_before == latent_after


def test_mlp_encoder_unknown_category():
    """Test handling of unknown categorical values."""
    encoder = MLPBlueprintEncoder(latent_dim=128)

    train_bp = TaskBlueprint(
        task_id="t1", round_id=1, domain="travel", context_type="synthetic",
        menu_size=4, gold_call_count=2, call_depth=1, dependency_density=0.5,
        cross_tool_coupling=0.3, parameter_graph_width=2, query_length=50,
        constraint_count=1, lexical_specificity=0.7, ambiguity_indicator=0.2,
        grounding_score=0.9, parser_robustness=0.8, semantic_fragility=0.3,
        repairability=0.7
    )

    encoder.fit_vocab([train_bp])

    # Test with unknown domain
    test_bp = TaskBlueprint(
        task_id="t2", round_id=1, domain="unknown_domain", context_type="synthetic",
        menu_size=4, gold_call_count=2, call_depth=1, dependency_density=0.5,
        cross_tool_coupling=0.3, parameter_graph_width=2, query_length=50,
        constraint_count=1, lexical_specificity=0.7, ambiguity_indicator=0.2,
        grounding_score=0.9, parser_robustness=0.8, semantic_fragility=0.3,
        repairability=0.7
    )

    latent = encoder.encode(test_bp)
    assert len(latent) == 128
