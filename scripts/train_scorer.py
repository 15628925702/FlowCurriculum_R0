#!/usr/bin/env python
from __future__ import annotations

import argparse
import json

from flowcurriculum_r0.common.config import load_config, project_root
from flowcurriculum_r0.common.run_metadata import attach_run_metadata
from flowcurriculum_r0.scorer import train_linear_scorer


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="configs/scorer_smoke.json")
    args = parser.parse_args()

    root = project_root()
    config_path = root / args.config
    config = load_config(config_path)
    result = attach_run_metadata(
        train_linear_scorer(config, root),
        root,
        args.config,
        config,
    )
    print(json.dumps(result, ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()
