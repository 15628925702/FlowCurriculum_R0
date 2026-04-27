# FlowCurriculum-R0

Flow matching for curriculum generation in zero-data self-evolving tool agents.

## Overview

FlowCurriculum-R0 implements a curriculum learning system that uses flow matching to guide task generation for training tool-using agents. The system learns to generate progressively challenging tasks that maximize learning efficiency.

## Current Status

- **Engineering Progress**: 60%
- **Paper-level Progress**: 43%
- **Tests**: 46 passing
- **Experiments**: 30 completed (EXP-0001 to EXP-0030)

### Completed Components

- ✅ Task buffer and blueprint extraction
- ✅ Difficulty scorer (heuristic, linear, MLP)
- ✅ Flow-guided sampling with velocity fields (linear, MLP)
- ✅ Blueprint verbalization and execution loop
- ✅ Curriculum evaluation and strategy comparison
- ✅ Checkpoint metadata and compatibility protocol
- ✅ Diversity-aware pairing and OT pairing
- ✅ Multi-strategy comparison (baseline, frontier replay, flow-guided)

### Key Results

- **Curriculum Improvement**: +6.25% success rate over baseline
- **Learning Curve**: 0.60 → 0.85 over 3 rounds
- **Flow-Guided**: 100% success rate on verbalized tasks
- **OT Pairing**: 98.3% improvement in large-scale diversity

## Quick Start

### Installation

```bash
pip install -e .
```

### Run Complete Curriculum Loop

```bash
PYTHONPATH=src python scripts/run_verbalized_loop.py configs/verbalized_loop_smoke.json
```

### Evaluate Curriculum

```bash
PYTHONPATH=src python scripts/evaluate_curriculum.py runs/verbalized_loop_smoke/buffer.jsonl
```

### Compare Strategies

```bash
PYTHONPATH=src python scripts/compare_curriculum_strategies.py configs/strategy_comparison_smoke.json
```

## Architecture

### Core Modules

- **baseline**: Synthetic task generation and solver
- **buffer**: Task storage and querying (JSONL-based)
- **blueprint**: Task feature extraction
- **scorer**: Difficulty prediction (heuristic, linear, MLP)
- **flow**: Latent flow matching and guided sampling
- **verbalizer**: Blueprint-to-prompt conversion

### Key Scripts

- `run_verbalized_loop.py`: Complete verbalized curriculum loop
- `compare_curriculum_strategies.py`: Compare curriculum strategies
- `evaluate_curriculum.py`: Compute curriculum metrics
- `train_mlp_scorer.py`: Train MLP difficulty scorer
- `train_mlp_flow.py`: Train MLP velocity field

## Documentation

- `management/PROJECT_STATUS.md`: Current progress and verification results
- `docs/IMPLEMENTATION_GAP_ANALYSIS.md`: Gap analysis vs. blueprint
- `specs/modules/`: Module specifications
- `experiments/EXPERIMENT_INDEX.md`: All experiments
- `experiments/reports/`: Detailed experiment reports

## Testing

```bash
pytest -q
```

## Limitations

- Synthetic solver (not real Tool-R0 Generator/Solver/Verifier)
- Small-scale smoke tests (30-40 tasks)
- No pass@K or multi-sampling features
- No formal benchmark or ablation studies

## Next Steps

1. Integrate with real Tool-R0 Generator/Solver/Verifier
2. Scale up to larger datasets (1000+ tasks)
3. Implement ablation studies
4. Add pass@K and sample efficiency metrics
5. Visualize learning curves and phase portraits

## Project Structure

```text
flowcurriculum-r0/
├── README.md
├── docs/                    # Design and gap analysis
├── management/              # Project status and planning
├── experiments/             # Experiment reports
├── specs/                   # Module specifications
├── src/                     # Source code
├── configs/                 # Configuration files
├── scripts/                 # Executable scripts
├── tests/                   # Unit tests
└── runs/                    # Experiment outputs
```

## References

See `/root/方案2/设计文档/FlowCurriculum_R0_Blueprint.pdf` for the original design document.
