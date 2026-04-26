import json
from pathlib import Path

from flowcurriculum_r0.flow import (
    aggregate_protocol_results,
    assess_protocol_results,
    evaluate_checkpoint_compatibility,
    evaluate_scenario_criteria,
    expand_protocol_scenarios,
)


def test_flow_eval_protocol_aggregate_flags_scenarios() -> None:
    results = [
        {
            "scenario_name": "base",
            "pool_diversity": {"frontier_coverage_entropy": 0.0},
            "comparison_explanation": {
                "frontier_alignment_delta": 0.0,
                "coverage_entropy_delta": 0.0,
                "mean_guidance_shift_delta": 0.0,
                "primary_difference": "same_bucket_mix",
            },
        },
        {
            "scenario_name": "diverse",
            "pool_diversity": {"frontier_coverage_entropy": 1.0},
            "comparison_explanation": {
                "frontier_alignment_delta": 0.1,
                "coverage_entropy_delta": -0.5,
                "mean_guidance_shift_delta": -2.0,
                "primary_difference": "domain_mix",
            },
        },
    ]

    aggregate = aggregate_protocol_results(results)

    assert aggregate["mean_frontier_alignment_delta"] == 0.05
    assert aggregate["mean_coverage_entropy_delta"] == -0.25
    assert aggregate["min_frontier_pool_entropy"] == 0.0
    assert aggregate["primary_difference_counts"] == {
        "domain_mix": 1,
        "same_bucket_mix": 1,
    }
    assert aggregate["scenario_flags"]["low_diversity_scenarios"] == ["base"]
    assert aggregate["scenario_flags"]["flow_entropy_drop_scenarios"] == ["diverse"]
    assert aggregate["scenario_flags"]["same_bucket_scenarios"] == ["base"]


def test_flow_eval_protocol_criteria_reports_pass_and_violations() -> None:
    result = {
        "scenario_name": "diverse",
        "pool_diversity": {"frontier_coverage_entropy": 1.1},
        "comparison_explanation": {
            "frontier_alignment_delta": 0.0,
            "coverage_entropy_delta": 0.0,
            "mean_guidance_shift_delta": -0.2,
            "primary_difference": "domain_mix",
        },
        "checkpoint_compatibility": {"compatible": True},
    }

    passed = evaluate_scenario_criteria(
        result,
        {
            "min_frontier_pool_entropy": 1.0,
            "min_coverage_entropy_delta": 0.0,
            "require_primary_difference_not_same_bucket": True,
        },
    )
    failed = evaluate_scenario_criteria(
        result,
        {
            "min_frontier_pool_entropy": 2.0,
            "max_mean_guidance_shift_delta": -1.0,
        },
    )

    assert passed["passed"] is True
    assert failed["passed"] is False
    assert [item["criterion"] for item in failed["violations"]] == [
        "min_frontier_pool_entropy",
        "max_mean_guidance_shift_delta",
    ]


def test_flow_eval_protocol_criteria_can_require_checkpoint_compatibility() -> None:
    result = {
        "pool_diversity": {"frontier_coverage_entropy": 1.0},
        "comparison_explanation": {
            "frontier_alignment_delta": 0.0,
            "coverage_entropy_delta": 0.0,
            "mean_guidance_shift_delta": 0.0,
            "primary_difference": "domain_mix",
        },
        "checkpoint_compatibility": {
            "compatible": False,
            "actual": {"flow_checkpoint": "a"},
            "expected": {"flow_checkpoint": "b"},
        },
    }

    criteria = evaluate_scenario_criteria(
        result,
        {"require_checkpoint_compatibility": True},
    )

    assert criteria["passed"] is False
    assert criteria["violations"][0]["criterion"] == "require_checkpoint_compatibility"


def test_flow_eval_protocol_criteria_can_require_checkpoint_metadata_mode() -> None:
    result = {
        "pool_diversity": {"frontier_coverage_entropy": 1.0},
        "comparison_explanation": {
            "frontier_alignment_delta": 0.0,
            "coverage_entropy_delta": 0.0,
            "mean_guidance_shift_delta": 0.0,
            "primary_difference": "domain_mix",
        },
        "checkpoint_compatibility": {
            "compatible": True,
            "mode": "path",
        },
    }

    criteria = evaluate_scenario_criteria(
        result,
        {"require_checkpoint_metadata_mode": True},
    )

    assert criteria["passed"] is False
    assert criteria["violations"][0]["criterion"] == "require_checkpoint_metadata_mode"


def test_flow_eval_protocol_checkpoint_compatibility_compares_expected_paths() -> None:
    compatible = evaluate_checkpoint_compatibility(
        {
            "scorer_checkpoint": "artifacts/scorer/missing_expected_scorer.json",
            "flow_checkpoint": "artifacts/flow/missing_expected_flow.json",
        },
        {
            "scorer_checkpoint": "artifacts/scorer/missing_expected_scorer.json",
            "flow_checkpoint": "artifacts/flow/missing_expected_flow.json",
        },
    )
    incompatible = evaluate_checkpoint_compatibility(
        {"scorer_checkpoint": "old", "flow_checkpoint": "new"},
        {"scorer_checkpoint": "expected", "flow_checkpoint": "new"},
    )

    assert compatible["checked"] is True
    assert compatible["compatible"] is True
    assert compatible["mode"] == "path"
    assert compatible["mismatched_fields"] == []
    assert incompatible["compatible"] is False
    assert incompatible["mismatched_fields"] == ["scorer_checkpoint.path"]


def test_flow_eval_protocol_checkpoint_compatibility_prefers_checkpoint_metadata(
    tmp_path: Path,
) -> None:
    root = tmp_path
    actual_scorer = root / "artifacts/scorer/actual.json"
    expected_scorer = root / "artifacts/scorer/expected.json"
    actual_flow = root / "artifacts/flow/actual.json"
    expected_flow = root / "artifacts/flow/expected.json"
    metadata = {
        "artifact_family": "linear_checkpoint",
        "run_name": "diverse_training",
        "training_config_hash": "same-config",
        "provenance_hash": "same-prov",
        "input_fingerprints": {
            "training_records_path": {"sha256": "aaa", "bytes": 10, "lines": 2, "path": "x"}
        },
    }
    _write_checkpoint(actual_scorer, "linear_difficulty_scorer", metadata)
    _write_checkpoint(expected_scorer, "linear_difficulty_scorer", metadata)
    _write_checkpoint(actual_flow, "linear_velocity_field", metadata)
    _write_checkpoint(expected_flow, "linear_velocity_field", metadata)

    compatible = evaluate_checkpoint_compatibility(
        {
            "scorer_checkpoint": "artifacts/scorer/actual.json",
            "flow_checkpoint": "artifacts/flow/actual.json",
        },
        {
            "scorer_checkpoint": "artifacts/scorer/expected.json",
            "flow_checkpoint": "artifacts/flow/expected.json",
        },
        root,
    )

    assert compatible["checked"] is True
    assert compatible["compatible"] is True
    assert compatible["mode"] == "checkpoint_metadata"
    assert "scorer_checkpoint.provenance_hash" in compatible["matched_fields"]
    assert "flow_checkpoint.training_config_hash" in compatible["matched_fields"]


def test_flow_eval_protocol_checkpoint_compatibility_reports_metadata_mismatches(
    tmp_path: Path,
) -> None:
    root = tmp_path
    actual_scorer = root / "artifacts/scorer/actual.json"
    expected_scorer = root / "artifacts/scorer/expected.json"
    scorer_actual_metadata = {
        "artifact_family": "linear_difficulty_scorer",
        "run_name": "actual_run",
        "training_config_hash": "actual-config",
        "provenance_hash": "actual-prov",
        "input_fingerprints": {"features_path": {"sha256": "aaa"}},
    }
    scorer_expected_metadata = {
        "artifact_family": "linear_difficulty_scorer",
        "run_name": "expected_run",
        "training_config_hash": "expected-config",
        "provenance_hash": "expected-prov",
        "input_fingerprints": {"features_path": {"sha256": "bbb"}},
    }
    _write_checkpoint(actual_scorer, "linear_difficulty_scorer", scorer_actual_metadata)
    _write_checkpoint(expected_scorer, "linear_difficulty_scorer", scorer_expected_metadata)

    compatibility = evaluate_checkpoint_compatibility(
        {"scorer_checkpoint": "artifacts/scorer/actual.json"},
        {"scorer_checkpoint": "artifacts/scorer/expected.json"},
        root,
    )

    assert compatibility["compatible"] is False
    assert compatibility["mode"] == "checkpoint_metadata"
    assert compatibility["mismatched_fields"] == [
        "scorer_checkpoint.run_name",
        "scorer_checkpoint.training_config_hash",
        "scorer_checkpoint.provenance_hash",
        "scorer_checkpoint.input_fingerprints",
    ]
    assert compatibility["checkpoint_results"]["scorer_checkpoint"]["compatible"] is False
    assert compatibility["checkpoint_results"]["scorer_checkpoint"]["mismatched_fields"] == [
        "run_name",
        "training_config_hash",
        "provenance_hash",
        "input_fingerprints",
    ]


def test_flow_eval_protocol_checkpoint_compatibility_reports_partial_metadata_mismatches(
    tmp_path: Path,
) -> None:
    root = tmp_path
    actual_flow = root / "artifacts/flow/actual.json"
    expected_flow = root / "artifacts/flow/expected.json"
    actual_metadata = {
        "artifact_family": "linear_velocity_field",
        "run_name": "diverse_training",
        "training_config_hash": "same-config",
        "provenance_hash": "actual-prov",
        "input_fingerprints": {"training_records_path": {"sha256": "actual-sha"}},
    }
    expected_metadata = {
        "artifact_family": "linear_velocity_field",
        "run_name": "diverse_training",
        "training_config_hash": "same-config",
        "provenance_hash": "expected-prov",
        "input_fingerprints": {"training_records_path": {"sha256": "expected-sha"}},
    }
    _write_checkpoint(actual_flow, "linear_velocity_field", actual_metadata)
    _write_checkpoint(expected_flow, "linear_velocity_field", expected_metadata)

    compatibility = evaluate_checkpoint_compatibility(
        {"flow_checkpoint": "artifacts/flow/actual.json"},
        {"flow_checkpoint": "artifacts/flow/expected.json"},
        root,
    )

    assert compatibility["compatible"] is False
    assert compatibility["mode"] == "checkpoint_metadata"
    assert compatibility["matched_fields"] == [
        "flow_checkpoint.artifact_family",
        "flow_checkpoint.run_name",
        "flow_checkpoint.training_config_hash",
    ]
    assert compatibility["mismatched_fields"] == [
        "flow_checkpoint.provenance_hash",
        "flow_checkpoint.input_fingerprints",
    ]
    assert compatibility["checkpoint_results"]["flow_checkpoint"]["matched_fields"] == [
        "artifact_family",
        "run_name",
        "training_config_hash",
    ]


def test_flow_eval_protocol_checkpoint_compatibility_falls_back_when_metadata_missing(
    tmp_path: Path,
) -> None:
    root = tmp_path
    checkpoint = root / "artifacts/scorer/diverse.json"
    _write_checkpoint(checkpoint, "linear_difficulty_scorer", None)

    compatibility = evaluate_checkpoint_compatibility(
        {"scorer_checkpoint": "artifacts/scorer/diverse.json"},
        {"scorer_checkpoint": "artifacts/scorer/diverse.json"},
        root,
    )

    assert compatibility["compatible"] is True
    assert compatibility["mode"] == "path"
    assert compatibility["matched_fields"] == ["scorer_checkpoint.path"]
    assert compatibility["checkpoint_results"]["scorer_checkpoint"]["mode"] == "path"


def test_flow_eval_protocol_assessment_collects_scenario_violations() -> None:
    assessment = assess_protocol_results(
        [
            {
                "scenario_name": "ok",
                "criteria_result": {"passed": True, "violations": []},
            },
            {
                "scenario_name": "bad",
                "criteria_result": {
                    "passed": False,
                    "violations": [{"criterion": "min_coverage_entropy_delta"}],
                },
            },
        ]
    )

    assert assessment["passed"] is False
    assert assessment["violations"] == [
        {"scenario_name": "bad", "criterion": "min_coverage_entropy_delta"}
    ]


def test_flow_eval_protocol_expands_scenario_sweeps() -> None:
    scenarios = [
        {
            "name": "diverse",
            "config": "configs/sampler_compare_diverse.json",
            "criteria": {"min_frontier_pool_entropy": 1.0},
            "overrides": {"sample_count": 8},
            "sweeps": [
                {
                    "name": "r1",
                    "overrides": {"round_id": 1, "buffer_dir": "data/buffers/r1"},
                },
                {
                    "name": "r2",
                    "overrides": {"round_id": 2, "buffer_dir": "data/buffers/r2"},
                    "criteria": {"min_coverage_entropy_delta": 0.0},
                },
            ],
        }
    ]

    expanded = expand_protocol_scenarios(scenarios)

    assert [scenario["name"] for scenario in expanded] == ["diverse_r1", "diverse_r2"]
    assert expanded[0]["overrides"]["sample_count"] == 8
    assert expanded[0]["overrides"]["round_id"] == 1
    assert expanded[1]["criteria"] == {
        "min_frontier_pool_entropy": 1.0,
        "min_coverage_entropy_delta": 0.0,
    }


def _write_checkpoint(path: Path, model_type: str, metadata: dict | None) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = {"model_type": model_type, "checkpoint_metadata": metadata}
    if model_type == "linear_difficulty_scorer":
        payload.update(
            {
                "vectorizer": {
                    "numeric_stats": {},
                    "domain_values": [],
                    "error_type_values": [],
                },
                "feature_names": [],
                "weights": [],
                "bias": 0.0,
            }
        )
    else:
        payload.update(
            {
                "weights": [],
                "bias": [],
                "input_dim": 0,
                "output_dim": 0,
            }
        )
    path.write_text(json.dumps(payload), encoding="utf-8")
