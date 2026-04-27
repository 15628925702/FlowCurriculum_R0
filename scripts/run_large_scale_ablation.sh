#!/bin/bash
# Run large-scale ablation study
# This script runs the full ablation study with large-scale configuration
# Expected runtime: ~2-3 hours for 6 ablations × 5 rounds × 50 tasks

set -e

CONFIG=${1:-configs/ablation_large_scale.json}
OUTPUT_DIR=${2:-runs/ablation_large_scale}

echo "=========================================="
echo "Large-Scale Ablation Study"
echo "=========================================="
echo "Config: $CONFIG"
echo "Output: $OUTPUT_DIR"
echo ""
echo "This will run 6 ablations with:"
echo "  - 5 rounds per ablation"
echo "  - 50 tasks per round"
echo "  - Total: ~1500 curriculum tasks"
echo ""
echo "Estimated runtime: 2-3 hours"
echo ""
read -p "Continue? (y/n) " -n 1 -r
echo
if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    echo "Aborted."
    exit 1
fi

echo ""
echo "Starting ablation study..."
echo ""

PYTHONPATH=src python scripts/run_ablation_study.py "$CONFIG"

echo ""
echo "=========================================="
echo "Ablation study completed!"
echo "=========================================="
echo ""
echo "Results saved to: $OUTPUT_DIR"
echo ""
echo "Generated files:"
echo "  - ablation_results.jsonl"
echo "  - ablation_report.md"
echo "  - curriculum_phase_portrait.png"
echo ""
echo "View report:"
echo "  cat $OUTPUT_DIR/ablation_report.md"
echo ""
