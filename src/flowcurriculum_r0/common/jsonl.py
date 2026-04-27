from __future__ import annotations

import json
from pathlib import Path
from typing import Iterable, Iterator


def append_jsonl(path: str | Path, rows: Iterable[dict]) -> None:
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("a", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False, sort_keys=True))
            f.write("\n")


def write_jsonl(path: str | Path, rows: Iterable[dict]) -> None:
    """Write rows to JSONL file (overwrite if exists)."""
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False, sort_keys=True))
            f.write("\n")


def read_jsonl(path: str | Path) -> Iterator[dict]:
    source = Path(path)
    if not source.exists():
        return
    with source.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                yield json.loads(line)
