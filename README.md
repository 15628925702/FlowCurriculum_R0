# FlowCurriculum-R0

Flow matching for curriculum generation in zero-data self-evolving tool agents.

## Overview

FlowCurriculum-R0 studies how to replace heuristic curriculum shaping in Tool-R0 style self-evolving agents with:

- richer difficulty feedback
- task blueprint representations
- frontier-conditioned flow matching

The current repository contains:

- a full end-to-end research prototype
- tool-use task generation and verification scaffolding
- scorer / flow / verbalization / evaluation modules
- experiment tracking, reports, and management docs

## Current Status

See canonical status documents instead of legacy root-level reports:

- [management/PROJECT_STATUS.md](/root/flowcurriculum-r0/management/PROJECT_STATUS.md)
- [management/NEXT_ACTIONS.md](/root/flowcurriculum-r0/management/NEXT_ACTIONS.md)
- [docs/PROJECT_OVERVIEW.md](/root/flowcurriculum-r0/docs/PROJECT_OVERVIEW.md)
- [docs/ROADMAP.md](/root/flowcurriculum-r0/docs/ROADMAP.md)
- [docs/RUN_GUIDE.md](/root/flowcurriculum-r0/docs/RUN_GUIDE.md)

## Quick Start

### Install

```bash
pip install -e .
```

### Run the complete FlowCurriculum loop

```bash
cd /root/flowcurriculum-r0
export LOCAL_MODEL_PATH=/root/models/Qwen2.5-VL-7B-Instruct
PYTHONPATH=src python scripts/run_flowcurriculum_complete.py
```

### Run the large-scale experiment entrypoint

```bash
cd /root/flowcurriculum-r0
export LOCAL_MODEL_PATH=/root/models/Qwen2.5-VL-7B-Instruct
PYTHONPATH=src python scripts/run_large_scale_experiment.py \
  --config configs/full_system_500.json \
  --output runs/full_system_500
```

### Run tests

```bash
pytest -q
```

## Documentation Map

- `docs/`: long-lived guides, overview, architecture-facing explanations
- `management/`: status, milestones, risks, next actions, decisions
- `experiments/reports/`: experiment-by-experiment evidence trail
- `sessions/`: chronological handoff and session logs
- `specs/`: module and data schema specs

## Project Structure

```text
flowcurriculum-r0/
├── README.md
├── configs/
├── docs/
├── experiments/
├── management/
├── runs/
├── scripts/
├── sessions/
├── specs/
├── src/
└── tests/
```

## Reference

Primary design source:

- `/root/方案2/设计文档/FlowCurriculum_R0_Blueprint.pdf`
