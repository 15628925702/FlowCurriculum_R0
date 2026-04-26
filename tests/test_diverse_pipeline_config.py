from flowcurriculum_r0.common.config import load_config, project_root


def test_diverse_training_pipeline_config_paths_align_with_protocol() -> None:
    root = project_root()
    pipeline = load_config(root / "configs/diverse_training_pipeline.json")
    protocol = load_config(root / "configs/flow_eval_protocol_smoke.json")

    retrained = [
        scenario for scenario in protocol["scenarios"] if scenario["name"] == "diverse_retrained"
    ][0]
    diverse_flow = [
        scenario
        for scenario in protocol["scenarios"]
        if scenario["name"] == "diverse_retrained_diverse_flow"
    ][0]

    assert retrained["overrides"]["scorer_checkpoint"] == pipeline["scorer"]["checkpoint_path"]
    assert retrained["overrides"]["flow_checkpoint"] == pipeline["flow_train"]["checkpoint_path"]
    assert diverse_flow["overrides"]["scorer_checkpoint"] == pipeline["scorer"]["checkpoint_path"]
    assert diverse_flow["overrides"]["flow_checkpoint"] == pipeline["flow_train"]["checkpoint_path"]
    assert diverse_flow["expected_checkpoints"]["scorer_checkpoint"] == pipeline["scorer"]["checkpoint_path"]
    assert diverse_flow["expected_checkpoints"]["flow_checkpoint"] == pipeline["flow_train"]["checkpoint_path"]
    assert diverse_flow["criteria"]["require_checkpoint_compatibility"] is True
    assert diverse_flow["overrides"]["flow_guided_diversify_by"] == "domain"
    assert pipeline["flow_pairs"]["scorer_checkpoint"] == pipeline["scorer"]["checkpoint_path"]
    assert pipeline["flow_train"]["pairs_path"] == pipeline["flow_pairs"]["pairs_path"]


def test_multisplit_protocol_uses_diverse_checkpoints() -> None:
    root = project_root()
    pipeline = load_config(root / "configs/diverse_training_pipeline.json")
    protocol = load_config(root / "configs/flow_eval_protocol_multisplit.json")
    scenario = protocol["scenarios"][0]

    assert scenario["overrides"]["scorer_checkpoint"] == pipeline["scorer"]["checkpoint_path"]
    assert scenario["overrides"]["flow_checkpoint"] == pipeline["flow_train"]["checkpoint_path"]
    assert scenario["expected_checkpoints"]["scorer_checkpoint"] == pipeline["scorer"]["checkpoint_path"]
    assert scenario["expected_checkpoints"]["flow_checkpoint"] == pipeline["flow_train"]["checkpoint_path"]
    assert scenario["criteria"]["require_checkpoint_compatibility"] is True
    assert scenario["overrides"]["flow_guided_diversify_by"] == "domain"
    assert len(scenario["sweeps"]) == 3


def test_checkpoint_guardrail_protocol_mismatches_smoke_and_diverse_checkpoints() -> None:
    root = project_root()
    pipeline = load_config(root / "configs/diverse_training_pipeline.json")
    protocol = load_config(root / "configs/flow_eval_protocol_checkpoint_guardrail.json")
    scenario = protocol["scenarios"][0]

    assert scenario["overrides"]["scorer_checkpoint"] == pipeline["scorer"]["checkpoint_path"]
    assert scenario["overrides"]["flow_checkpoint"] == pipeline["flow_train"]["checkpoint_path"]
    assert scenario["expected_checkpoints"]["scorer_checkpoint"] != pipeline["scorer"]["checkpoint_path"]
    assert scenario["expected_checkpoints"]["flow_checkpoint"] != pipeline["flow_train"]["checkpoint_path"]
    assert scenario["criteria"]["require_checkpoint_compatibility"] is True
    assert scenario["criteria"]["require_checkpoint_metadata_mode"] is True


def test_checkpoint_metadata_guardrail_protocol_keeps_scorer_and_mismatches_flow() -> None:
    root = project_root()
    pipeline = load_config(root / "configs/diverse_training_pipeline.json")
    protocol = load_config(root / "configs/flow_eval_protocol_checkpoint_metadata_guardrail.json")
    scenario = protocol["scenarios"][0]

    assert scenario["overrides"]["scorer_checkpoint"] == pipeline["scorer"]["checkpoint_path"]
    assert scenario["overrides"]["flow_checkpoint"] == pipeline["flow_train"]["checkpoint_path"]
    assert scenario["expected_checkpoints"]["scorer_checkpoint"] == pipeline["scorer"]["checkpoint_path"]
    assert scenario["expected_checkpoints"]["flow_checkpoint"] != pipeline["flow_train"]["checkpoint_path"]
    assert scenario["criteria"]["require_checkpoint_compatibility"] is True
    assert scenario["criteria"]["require_checkpoint_metadata_mode"] is True
