#!/usr/bin/env bash
# 生成所有论文图表

set -euo pipefail

cd "$(dirname "$0")/.."

echo "=========================================="
echo "生成论文图表"
echo "=========================================="

mkdir -p paper_figures

echo "[1/6] Phase Portrait..."
PYTHONPATH=src python -c "
from flowcurriculum_r0.visualization.curriculum_portrait import plot_curriculum_phase_portrait
from flowcurriculum_r0.common.jsonl import read_jsonl
results = list(read_jsonl('runs/ablation_study/ablation_results.jsonl'))
plot_curriculum_phase_portrait(results, 'paper_figures/phase_portrait.png')
"

echo "[2/6] Learning Curves..."
PYTHONPATH=src python src/flowcurriculum_r0/visualization/learning_curves.py

echo "[3/6] Ablation Comparison..."
PYTHONPATH=src python -c "
from flowcurriculum_r0.experiments.comparison import generate_ablation_report
generate_ablation_report('runs/ablation_study/ablation_results.jsonl', 'paper_figures/ablation_comparison.md')
"

echo "[4/6] Benchmark Results..."
PYTHONPATH=src python src/flowcurriculum_r0/visualization/benchmark_results.py

echo "[5/6] Coverage Diversity..."
PYTHONPATH=src python src/flowcurriculum_r0/visualization/coverage_diversity.py

echo "[6/6] Error Shift Profile..."
PYTHONPATH=src python src/flowcurriculum_r0/visualization/error_shift_profile.py

echo ""
echo "=========================================="
echo "完成！生成的图表："
echo "=========================================="
ls -lh paper_figures/
echo ""
echo "总计: $(ls paper_figures/ | wc -l) 个文件"
