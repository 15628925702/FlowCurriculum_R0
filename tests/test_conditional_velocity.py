"""Tests for conditional velocity field."""
import tempfile
from pathlib import Path

from flowcurriculum_r0.flow.conditional_velocity import ConditionalVelocityField
from flowcurriculum_r0.schemas.solver_state import SolverState


def test_conditional_velocity_basic():
    """Test basic conditional velocity prediction."""
    field = ConditionalVelocityField(latent_dim=128, hidden_dim=64, state_dim=7)

    z = [0.1] * 128
    u = 0.5
    h_t = SolverState(
        solver_id="solver-v1",
        round_id=2,
        overall_accuracy=0.75,
        recent_success_rate=0.8,
        error_counts={"grounding": 2, "none": 8},
        domain_accuracy={"travel": 0.8, "calendar": 0.7},
        depth_accuracy={"1": 0.9, "2": 0.6},
        improvement_rate=0.15,
        saturation_indicator=0.3,
    )

    velocity = field.predict(z, u, h_t)

    assert len(velocity) == 128
    assert all(isinstance(v, float) for v in velocity)


def test_conditional_velocity_without_state():
    """Test prediction without solver state (should use zeros)."""
    field = ConditionalVelocityField(latent_dim=128)

    z = [0.1] * 128
    u = 0.5

    velocity = field.predict(z, u, None)

    assert len(velocity) == 128


def test_conditional_velocity_save_load():
    """Test checkpoint save/load."""
    field = ConditionalVelocityField(latent_dim=128, hidden_dim=64)

    z = [0.1] * 128
    u = 0.5
    h_t = SolverState(
        solver_id="solver-v1",
        round_id=2,
        overall_accuracy=0.75,
        recent_success_rate=0.8,
        error_counts={"none": 10},
        domain_accuracy={"travel": 0.8},
        depth_accuracy={"1": 0.9},
        improvement_rate=0.15,
        saturation_indicator=0.3,
    )

    velocity_before = field.predict(z, u, h_t)

    with tempfile.TemporaryDirectory() as tmpdir:
        path = Path(tmpdir) / "conditional_flow.json"
        field.save(path)

        loaded = ConditionalVelocityField.load(path)
        velocity_after = loaded.predict(z, u, h_t)

    assert velocity_before == velocity_after


def test_solver_state_features():
    """Test solver state feature extraction."""
    state = SolverState(
        solver_id="solver-v1",
        round_id=2,
        overall_accuracy=0.75,
        recent_success_rate=0.8,
        error_counts={"grounding": 3, "semantic": 2, "none": 15},
        domain_accuracy={"travel": 0.8, "calendar": 0.7},
        depth_accuracy={"1": 0.9, "2": 0.6},
        improvement_rate=0.15,
        saturation_indicator=0.3,
    )

    features = state.to_features()

    assert len(features) == 7
    assert features[0] == 0.75  # overall_accuracy
    assert features[1] == 0.8   # recent_success_rate
    assert features[2] == 0.15  # improvement_rate
    assert features[3] == 0.3   # saturation_indicator
