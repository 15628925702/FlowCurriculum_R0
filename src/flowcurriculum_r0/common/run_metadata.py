from __future__ import annotations

import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import Any


def build_run_metadata(
    root: Path,
    config_path: str | Path,
    config: dict[str, Any],
) -> dict[str, Any]:
    config_path = Path(config_path)
    absolute_config_path = config_path if config_path.is_absolute() else root / config_path
    return {
        "timestamp_utc": datetime.now(UTC).isoformat(),
        "command": list(sys.argv),
        "config_path": _relative_or_string(absolute_config_path, root),
        "config": config,
        "git": {
            "commit": _git_output(root, ["rev-parse", "HEAD"]),
            "branch": _git_output(root, ["rev-parse", "--abbrev-ref", "HEAD"]),
            "dirty": bool(_git_output(root, ["status", "--short"])),
        },
    }


def attach_run_metadata(
    payload: dict[str, Any],
    root: Path,
    config_path: str | Path,
    config: dict[str, Any],
) -> dict[str, Any]:
    payload["metadata"] = build_run_metadata(root, config_path, config)
    return payload


def _git_output(root: Path, args: list[str]) -> str:
    try:
        return subprocess.check_output(
            ["git", *args],
            cwd=root,
            text=True,
            stderr=subprocess.DEVNULL,
        ).strip()
    except (OSError, subprocess.CalledProcessError):
        return ""


def _relative_or_string(path: Path, root: Path) -> str:
    try:
        return str(path.relative_to(root))
    except ValueError:
        return str(path)
