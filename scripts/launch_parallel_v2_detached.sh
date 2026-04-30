#!/usr/bin/env bash
# Launch no_flow_500_v2 and full_system_500_v2 in parallel, each on its own GPU.
# baseline_500_v2 is already complete.
set -euo pipefail

ROOT="/root/flowcurriculum-r0"
cd "$ROOT"
mkdir -p logs

# Kill stale sessions if they exist
for s in flow_baseline_v3 flow_noflow_v3 flow_fullsys_v3; do
    tmux has-session -t "$s" 2>/dev/null && tmux kill-session -t "$s" && echo "Killed stale session: $s"
done

# baseline_cmp_v3 on GPU 0
tmux new-session -d -s flow_baseline_v3 \
    "cd $ROOT && CUDA_VISIBLE_DEVICES=0 PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True \
        python -u scripts/run_flowcurriculum_complete.py \
        --config configs/baseline_cmp_v3.json \
        2>&1 | tee logs/baseline_cmp_v3.log"

# no_flow_cmp_v3 on GPU 1
tmux new-session -d -s flow_noflow_v3 \
    "cd $ROOT && CUDA_VISIBLE_DEVICES=1 PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True \
        python -u scripts/run_flowcurriculum_complete.py \
        --config configs/no_flow_cmp_v3.json \
        2>&1 | tee logs/no_flow_cmp_v3.log"

# full_system_cmp_v3 on GPU 2
tmux new-session -d -s flow_fullsys_v3 \
    "cd $ROOT && CUDA_VISIBLE_DEVICES=2 PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True \
        python -u scripts/run_flowcurriculum_complete.py \
        --config configs/full_system_cmp_v3.json \
        2>&1 | tee logs/full_system_cmp_v3.log"

echo ""
echo "Started three parallel experiments:"
echo "  baseline_cmp_v3    -> GPU 0 | tmux attach -t flow_baseline_v3"
echo "  no_flow_cmp_v3     -> GPU 1 | tmux attach -t flow_noflow_v3"
echo "  full_system_cmp_v3 -> GPU 2 | tmux attach -t flow_fullsys_v3"
echo ""
echo "Monitor:"
echo "  tail -f logs/baseline_cmp_v3.log"
echo "  tail -f logs/no_flow_cmp_v3.log"
echo "  tail -f logs/full_system_cmp_v3.log"
