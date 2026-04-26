from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any


def build_checkpoint_metadata(
    *,
    root: Path,
    artifact_type: str,
    artifact_family: str,
    training_config: dict[str, Any],
    input_paths: dict[str, str | Path],
    training_data_summary: dict[str, Any] | None = None,
) -> dict[str, Any]:
    normalized_training_config = _normalize_value(training_config, root)
    normalized_input_paths = {
        key: _relative_or_string(_resolve_path(path, root), root)
        for key, path in input_paths.items()
    }
    input_fingerprints = {
        key: build_file_fingerprint(path, root)
        for key, path in input_paths.items()
    }
    input_fingerprint_hashes = {
        key: fingerprint["sha256"] for key, fingerprint in input_fingerprints.items()
    }
    training_config_hash = hash_json(normalized_training_config)
    provenance_payload = {
        "artifact_type": artifact_type,
        "artifact_family": artifact_family,
        "run_name": normalized_training_config.get("run_name", ""),
        "training_config_hash": training_config_hash,
        "input_fingerprint_hashes": input_fingerprint_hashes,
    }
    metadata = {
        "schema_version": "checkpoint_metadata_v1",
        "artifact_type": artifact_type,
        "artifact_family": artifact_family,
        "run_name": normalized_training_config.get("run_name", ""),
        "training_config": normalized_training_config,
        "training_config_hash": training_config_hash,
        "input_paths": normalized_input_paths,
        "input_fingerprints": input_fingerprints,
        "provenance_hash": hash_json(provenance_payload),
    }
    if training_data_summary is not None:
        metadata["training_data_summary"] = _normalize_value(training_data_summary, root)
    return metadata


def build_file_fingerprint(path: str | Path, root: Path) -> dict[str, Any]:
    absolute_path = _resolve_path(path, root)
    data = absolute_path.read_bytes()
    line_count = data.count(b"\n")
    if data and not data.endswith(b"\n"):
        line_count += 1
    return {
        "path": _relative_or_string(absolute_path, root),
        "sha256": hashlib.sha256(data).hexdigest(),
        "bytes": len(data),
        "lines": line_count,
    }


def hash_json(value: Any) -> str:
    payload = json.dumps(
        value,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    )
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def inspect_checkpoint(path: str | Path, root: Path | None = None) -> dict[str, Any]:
    absolute_path = _resolve_path(path, root) if root is not None else Path(path)
    result: dict[str, Any] = {
        "path": _relative_or_string(absolute_path, root) if root is not None else str(absolute_path),
        "exists": absolute_path.exists(),
        "model_type": "",
        "checkpoint_metadata": None,
        "load_error": "",
    }
    if not absolute_path.exists():
        result["load_error"] = "missing"
        return result
    try:
        payload = json.loads(absolute_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        result["load_error"] = str(exc)
        return result
    if not isinstance(payload, dict):
        result["load_error"] = "checkpoint is not a JSON object"
        return result
    result["model_type"] = str(payload.get("model_type", ""))
    metadata = payload.get("checkpoint_metadata")
    if isinstance(metadata, dict):
        result["checkpoint_metadata"] = metadata
    return result


def _resolve_path(path: str | Path, root: Path) -> Path:
    candidate = Path(path)
    return candidate if candidate.is_absolute() else root / candidate


def _relative_or_string(path: Path, root: Path | None) -> str:
    if root is None:
        return str(path)
    try:
        return str(path.relative_to(root))
    except ValueError:
        return str(path)


def _normalize_value(value: Any, root: Path) -> Any:
    if isinstance(value, Path):
        return _relative_or_string(value, root)
    if isinstance(value, dict):
        return {
            str(key): _normalize_value(item, root)
            for key, item in sorted(value.items(), key=lambda item: str(item[0]))
        }
    if isinstance(value, (list, tuple)):
        return [_normalize_value(item, root) for item in value]
    return value
