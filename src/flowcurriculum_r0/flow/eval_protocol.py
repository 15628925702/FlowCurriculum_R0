from __future__ import annotations

from copy import deepcopy
from pathlib import Path
from typing import Any

from flowcurriculum_r0.common.config import load_config
from flowcurriculum_r0.common.checkpointing import inspect_checkpoint
from flowcurriculum_r0.flow.comparison import run_sampler_comparison


def run_flow_eval_protocol(protocol_config: dict[str, Any], root: Path) -> dict[str, Any]:
    scenarios = protocol_config.get("scenarios", [])
    if not isinstance(scenarios, list) or not scenarios:
        raise ValueError("flow eval protocol requires a non-empty scenarios list")

    scenario_results = []
    for scenario in expand_protocol_scenarios(scenarios):
        if not isinstance(scenario, dict):
            raise ValueError("Each flow eval scenario must be a JSON object")
        scenario_results.append(_run_scenario(scenario, root))
    protocol_assessment = assess_protocol_results(scenario_results)

    return {
        "protocol_name": protocol_config.get("protocol_name", "flow_eval_protocol"),
        "scenario_count": len(scenario_results),
        "scenarios": scenario_results,
        "aggregate": aggregate_protocol_results(scenario_results),
        "passed": protocol_assessment["passed"],
        "violations": protocol_assessment["violations"],
    }


def aggregate_protocol_results(scenario_results: list[dict[str, Any]]) -> dict[str, Any]:
    if not scenario_results:
        return {}
    frontier_alignment_deltas = [
        result["comparison_explanation"]["frontier_alignment_delta"]
        for result in scenario_results
    ]
    coverage_entropy_deltas = [
        result["comparison_explanation"]["coverage_entropy_delta"]
        for result in scenario_results
    ]
    guidance_shift_deltas = [
        result["comparison_explanation"]["mean_guidance_shift_delta"]
        for result in scenario_results
    ]
    frontier_pool_entropies = [
        result["pool_diversity"]["frontier_coverage_entropy"]
        for result in scenario_results
    ]
    primary_differences = [
        result["comparison_explanation"]["primary_difference"]
        for result in scenario_results
    ]
    return {
        "mean_frontier_alignment_delta": _mean(frontier_alignment_deltas),
        "mean_coverage_entropy_delta": _mean(coverage_entropy_deltas),
        "mean_guidance_shift_delta": _mean(guidance_shift_deltas),
        "min_frontier_pool_entropy": min(frontier_pool_entropies),
        "max_frontier_pool_entropy": max(frontier_pool_entropies),
        "primary_difference_counts": _counts(primary_differences),
        "scenario_flags": {
            "low_diversity_scenarios": [
                result["scenario_name"]
                for result in scenario_results
                if result["pool_diversity"]["frontier_coverage_entropy"] <= 0.0
            ],
            "flow_entropy_drop_scenarios": [
                result["scenario_name"]
                for result in scenario_results
                if result["comparison_explanation"]["coverage_entropy_delta"] < 0.0
            ],
            "same_bucket_scenarios": [
                result["scenario_name"]
                for result in scenario_results
                if result["comparison_explanation"]["primary_difference"] == "same_bucket_mix"
            ],
        },
    }


def expand_protocol_scenarios(scenarios: list[dict[str, Any]]) -> list[dict[str, Any]]:
    expanded = []
    for scenario in scenarios:
        sweeps = scenario.get("sweeps")
        if not sweeps:
            expanded.append(scenario)
            continue
        if not isinstance(sweeps, list):
            raise ValueError("scenario sweeps must be a list")
        for idx, sweep in enumerate(sweeps):
            if not isinstance(sweep, dict):
                raise ValueError("Each scenario sweep must be a JSON object")
            variant = deepcopy({key: value for key, value in scenario.items() if key != "sweeps"})
            suffix = str(sweep.get("name", f"sweep{idx}"))
            variant["name"] = f"{scenario.get('name', 'scenario')}_{suffix}"
            variant["overrides"] = _deep_merge(
                deepcopy(scenario.get("overrides", {})),
                sweep.get("overrides", {}),
            )
            if "criteria" in sweep:
                variant["criteria"] = _deep_merge(
                    deepcopy(scenario.get("criteria", {})),
                    sweep["criteria"],
                )
            expanded.append(variant)
    return expanded


def _run_scenario(scenario: dict[str, Any], root: Path) -> dict[str, Any]:
    scenario_name = str(scenario.get("name", "scenario"))
    config_path = scenario.get("config")
    if not config_path:
        raise ValueError(f"Flow eval scenario {scenario_name} is missing config")
    scenario_config = load_config(root / str(config_path))
    overrides = scenario.get("overrides", {})
    if overrides:
        scenario_config = _deep_merge(scenario_config, overrides)
    result = run_sampler_comparison(scenario_config, root)
    result["scenario_name"] = scenario_name
    result["config_path"] = str(config_path)
    result["criteria"] = scenario.get("criteria", {})
    result["checkpoint_compatibility"] = evaluate_checkpoint_compatibility(
        scenario_config,
        scenario.get("expected_checkpoints", {}),
        root,
    )
    result["criteria_result"] = evaluate_scenario_criteria(result, result["criteria"])
    return result


def assess_protocol_results(scenario_results: list[dict[str, Any]]) -> dict[str, Any]:
    violations = []
    for result in scenario_results:
        criteria_result = result.get("criteria_result", {})
        for violation in criteria_result.get("violations", []):
            violations.append(
                {
                    "scenario_name": result["scenario_name"],
                    **violation,
                }
            )
    return {"passed": not violations, "violations": violations}


def evaluate_scenario_criteria(result: dict[str, Any], criteria: dict[str, Any]) -> dict[str, Any]:
    violations = []
    if not criteria:
        return {"passed": True, "violations": violations}

    checks = {
        "min_frontier_pool_entropy": result["pool_diversity"]["frontier_coverage_entropy"],
        "min_coverage_entropy_delta": result["comparison_explanation"]["coverage_entropy_delta"],
        "min_frontier_alignment_delta": result["comparison_explanation"]["frontier_alignment_delta"],
        "max_mean_guidance_shift_delta": result["comparison_explanation"]["mean_guidance_shift_delta"],
    }
    for key, actual in checks.items():
        if key not in criteria:
            continue
        expected = float(criteria[key])
        if key.startswith("min_") and actual < expected:
            violations.append(_violation(key, actual, expected, "min"))
        if key.startswith("max_") and actual > expected:
            violations.append(_violation(key, actual, expected, "max"))

    if bool(criteria.get("require_primary_difference_not_same_bucket", False)):
        actual = result["comparison_explanation"]["primary_difference"]
        if actual == "same_bucket_mix":
            violations.append(
                {
                    "criterion": "require_primary_difference_not_same_bucket",
                    "actual": actual,
                    "expected": "not same_bucket_mix",
                }
            )

    if bool(criteria.get("require_checkpoint_compatibility", False)):
        compatibility = result.get("checkpoint_compatibility", {})
        if compatibility and not compatibility.get("compatible", True):
            violations.append(
                {
                    "criterion": "require_checkpoint_compatibility",
                    "actual": compatibility.get("actual", {}),
                    "expected": compatibility.get("expected", {}),
                }
            )

    if bool(criteria.get("require_checkpoint_metadata_mode", False)):
        compatibility = result.get("checkpoint_compatibility", {})
        actual_mode = compatibility.get("mode", "none")
        if actual_mode != "checkpoint_metadata":
            violations.append(
                {
                    "criterion": "require_checkpoint_metadata_mode",
                    "actual": actual_mode,
                    "expected": "checkpoint_metadata",
                }
            )

    return {"passed": not violations, "violations": violations}


def evaluate_checkpoint_compatibility(
    scenario_config: dict[str, Any],
    expected_checkpoints: dict[str, Any],
    root: Path | None = None,
) -> dict[str, Any]:
    actual_paths = {
        "scorer_checkpoint": str(scenario_config.get("scorer_checkpoint", "")),
        "flow_checkpoint": str(scenario_config.get("flow_checkpoint", "")),
    }
    expected_paths = {
        "scorer_checkpoint": str(expected_checkpoints.get("scorer_checkpoint", "")),
        "flow_checkpoint": str(expected_checkpoints.get("flow_checkpoint", "")),
    }
    if not expected_paths["scorer_checkpoint"] and not expected_paths["flow_checkpoint"]:
        return {
            "compatible": True,
            "checked": False,
            "mode": "none",
            "actual": {"paths": actual_paths, "checkpoints": {}},
            "expected": {"paths": expected_paths, "checkpoints": {}},
            "matched_fields": [],
            "mismatched_fields": [],
            "checkpoint_results": {},
        }

    actual_checkpoints = {
        key: inspect_checkpoint(path, root)
        for key, path in actual_paths.items()
        if path
    }
    expected_checkpoints_info = {
        key: inspect_checkpoint(path, root)
        for key, path in expected_paths.items()
        if path
    }
    matched_fields: list[str] = []
    mismatched_fields: list[str] = []
    checkpoint_results: dict[str, Any] = {}

    metadata_mode = _can_compare_checkpoint_metadata(
        actual_paths,
        expected_paths,
        actual_checkpoints,
        expected_checkpoints_info,
    )
    if metadata_mode:
        compatible = True
        for key in ("scorer_checkpoint", "flow_checkpoint"):
            expected_path = expected_paths[key]
            if not expected_path:
                continue
            actual_metadata = actual_checkpoints[key]["checkpoint_metadata"]
            expected_metadata = expected_checkpoints_info[key]["checkpoint_metadata"]
            field_matches = {
                "artifact_family": actual_metadata.get("artifact_family")
                == expected_metadata.get("artifact_family"),
                "run_name": actual_metadata.get("run_name") == expected_metadata.get("run_name"),
                "training_config_hash": actual_metadata.get("training_config_hash")
                == expected_metadata.get("training_config_hash"),
                "provenance_hash": actual_metadata.get("provenance_hash")
                == expected_metadata.get("provenance_hash"),
                "input_fingerprints": actual_metadata.get("input_fingerprints")
                == expected_metadata.get("input_fingerprints"),
            }
            checkpoint_matched_fields = [
                field_name for field_name, ok in field_matches.items() if ok
            ]
            checkpoint_mismatched_fields = [
                field_name for field_name, ok in field_matches.items() if not ok
            ]
            matched_fields.extend(
                f"{key}.{field_name}" for field_name in checkpoint_matched_fields
            )
            mismatched_fields.extend(
                f"{key}.{field_name}" for field_name in checkpoint_mismatched_fields
            )
            checkpoint_results[key] = {
                "checked": True,
                "compatible": not checkpoint_mismatched_fields,
                "mode": "checkpoint_metadata",
                "matched_fields": checkpoint_matched_fields,
                "mismatched_fields": checkpoint_mismatched_fields,
            }
            compatible = compatible and not checkpoint_mismatched_fields
        mode = "checkpoint_metadata"
    else:
        compatible = True
        for key in ("scorer_checkpoint", "flow_checkpoint"):
            expected_path = expected_paths[key]
            if not expected_path:
                continue
            path_matches = actual_paths[key] == expected_path
            compatible = compatible and path_matches
            if path_matches:
                matched_fields.append(f"{key}.path")
            else:
                mismatched_fields.append(f"{key}.path")
            checkpoint_results[key] = {
                "checked": True,
                "compatible": path_matches,
                "mode": "path",
                "matched_fields": ["path"] if path_matches else [],
                "mismatched_fields": [] if path_matches else ["path"],
            }
        mode = "path"

    return {
        "compatible": compatible,
        "checked": True,
        "mode": mode,
        "actual": {"paths": actual_paths, "checkpoints": actual_checkpoints},
        "expected": {"paths": expected_paths, "checkpoints": expected_checkpoints_info},
        "matched_fields": matched_fields,
        "mismatched_fields": mismatched_fields,
        "checkpoint_results": checkpoint_results,
    }


def _can_compare_checkpoint_metadata(
    actual_paths: dict[str, str],
    expected_paths: dict[str, str],
    actual_checkpoints: dict[str, dict[str, Any]],
    expected_checkpoints_info: dict[str, dict[str, Any]],
) -> bool:
    compared = False
    for key in ("scorer_checkpoint", "flow_checkpoint"):
        if not expected_paths[key]:
            continue
        compared = True
        actual_metadata = actual_checkpoints.get(key, {}).get("checkpoint_metadata")
        expected_metadata = expected_checkpoints_info.get(key, {}).get("checkpoint_metadata")
        if not isinstance(actual_metadata, dict) or not isinstance(expected_metadata, dict):
            return False
    return compared


def _violation(criterion: str, actual: float, expected: float, direction: str) -> dict[str, Any]:
    return {
        "criterion": criterion,
        "actual": actual,
        "expected": expected,
        "direction": direction,
    }


def _deep_merge(base: dict[str, Any], overrides: dict[str, Any]) -> dict[str, Any]:
    merged = deepcopy(base)
    for key, value in overrides.items():
        if isinstance(value, dict) and isinstance(merged.get(key), dict):
            merged[key] = _deep_merge(merged[key], value)
        else:
            merged[key] = value
    return merged


def _mean(values: list[float]) -> float:
    if not values:
        return 0.0
    return sum(values) / len(values)


def _counts(values: list[str]) -> dict[str, int]:
    counts: dict[str, int] = {}
    for value in values:
        counts[value] = counts.get(value, 0) + 1
    return dict(sorted(counts.items()))
