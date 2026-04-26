#!/usr/bin/env python
from __future__ import annotations

import argparse
import json

from flowcurriculum_r0.common.config import load_config, project_root
from flowcurriculum_r0.common.run_metadata import attach_run_metadata
from flowcurriculum_r0.scorer import export_scorer_data


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="configs/smoke.json")
    args = parser.parse_args()

    root = project_root()
    config_path = root / args.config
    config = load_config(config_path)
    result = attach_run_metadata(
        export_scorer_data(config, root),
        root,
        args.config,
        config,
    )
    output_dir = root / "runs" / str(config.get("run_name", "smoke"))
    summary_path = output_dir / "scorer_data_summary.json"
    summary_path.write_text(
        json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True),
        encoding="utf-8",
    )
    print(json.dumps(result, ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()
