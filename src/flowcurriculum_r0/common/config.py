from __future__ import annotations

import json
from pathlib import Path
from typing import Any


def load_config(path: str | Path) -> dict[str, Any]:
    """Load a JSON config file.

    The first project version intentionally uses JSON only so it works with the
    Python standard library. YAML can be added later if the config surface grows.
    """

    config_path = Path(path)
    with config_path.open("r", encoding="utf-8") as f:
        data = json.load(f)
    if not isinstance(data, dict):
        raise ValueError(f"Config must be a JSON object: {config_path}")
    return data


def project_root() -> Path:
    return Path(__file__).resolve().parents[3]
