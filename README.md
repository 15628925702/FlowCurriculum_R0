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

### 1. Install

```bash
cd /root/flowcurriculum-r0
pip install -e .
```

### 2. Start Qwen Service (Required)

```bash
# Start vLLM service with LoRA support
/tmp/start_qwen_service.sh

# Or manually:
nohup python -m vllm.entrypoints.openai.api_server \
    --model /root/models/Qwen2.5-VL-7B-Instruct \
    --host 0.0.0.0 \
    --port 8000 \
    --gpu-memory-utilization 0.9 \
    --max-model-len 4096 \
    --enable-lora \
    --max-lora-rank 64 \
    > /tmp/qwen_service.log 2>&1 &

# Verify service is running
curl http://localhost:8000/v1/models
```

### 3. Run Experiments

#### Quick Smoke Test (5 minutes)

```bash
python scripts/run_flowcurriculum_complete.py \
    --config configs/writeback_test.json
```

#### Full-Scale Experiments (4-6 hours each)

```bash
# Baseline: no flow, no curriculum
python scripts/run_flowcurriculum_complete.py \
    --config configs/baseline_500.json \
    > logs/baseline_500.log 2>&1

# No Flow: curriculum without flow matching
python scripts/run_flowcurriculum_complete.py \
    --config configs/no_flow_500.json \
    > logs/no_flow_500.log 2>&1

# Full System: complete FlowCurriculum
python scripts/run_flowcurriculum_complete.py \
    --config configs/full_system_500.json \
    > logs/full_system_500.log 2>&1
```

### 4. Check Results

```bash
# View experiment results
cat runs/baseline_500/experiment_results.json
cat runs/no_flow_500/experiment_results.json
cat runs/full_system_500/experiment_results.json

# Compare acceptance rates
jq '.acceptance_rate' runs/*/experiment_results.json
```

### 5. Run Tests

```bash
pytest -q
```

## Key Features

✅ **Complete Training Loop**
- Task generation with tool-use scenarios
- Solver execution with LoRA adapter
- GRPO training with group-relative advantages
- Adapter writeback for continuous improvement

✅ **Flow-Guided Curriculum**
- Blueprint encoding in latent space
- Frontier-conditioned flow matching
- Adaptive task difficulty progression

✅ **Tool-Use Support**
- Restaurant booking API simulation
- Tool call parsing and validation
- Oracle-based verification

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
