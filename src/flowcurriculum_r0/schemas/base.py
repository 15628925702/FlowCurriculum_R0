from __future__ import annotations

from dataclasses import asdict, is_dataclass
from enum import Enum
from typing import Any


def to_plain_dict(value: Any) -> Any:
    if isinstance(value, Enum):
        return value.value
    if is_dataclass(value):
        return {k: to_plain_dict(v) for k, v in asdict(value).items()}
    if isinstance(value, list):
        return [to_plain_dict(v) for v in value]
    if isinstance(value, tuple):
        return [to_plain_dict(v) for v in value]
    if isinstance(value, dict):
        return {k: to_plain_dict(v) for k, v in value.items()}
    return value
