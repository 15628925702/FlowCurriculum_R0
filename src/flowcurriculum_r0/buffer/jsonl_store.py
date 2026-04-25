from __future__ import annotations

from collections.abc import Callable, Iterable
from pathlib import Path
from typing import Generic, TypeVar

from flowcurriculum_r0.common.jsonl import append_jsonl, read_jsonl

T = TypeVar("T")


class JsonlStore(Generic[T]):
    def __init__(self, path: str | Path, from_dict: Callable[[dict], T]):
        self.path = Path(path)
        self.from_dict = from_dict

    def append(self, rows: Iterable[T]) -> None:
        append_jsonl(self.path, (row.to_dict() for row in rows))  # type: ignore[attr-defined]

    def replace(self, rows: Iterable[T]) -> None:
        if self.path.exists():
            self.path.unlink()
        self.append(rows)

    def load(self) -> list[T]:
        return [self.from_dict(row) for row in read_jsonl(self.path)]
