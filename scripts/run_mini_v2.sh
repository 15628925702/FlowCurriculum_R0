#!/bin/bash
# Mini v2 对比实验：5轮 × 20任务，验证代码正确性和趋势
# failure_rate=0.3, solver_sample_temperature=1.2

set -e
set -u

cd /root/flowcurriculum-r0
mkdir -p logs

log() { echo "[$(date '+%H:%M:%S')] $1"; }

run_exp() {
    local cfg=$1
    local name=$2
    log "=== 开始 $name ==="
    rm -rf "runs/$name"
    python scripts/run_flowcurriculum_complete.py --config "$cfg" > "logs/${name}.log" 2>&1
    log "=== 完成 $name ==="
    python3 -c "
import json
d = json.load(open('runs/$name/experiment_results.json'))
print(f'  total={d[\"total_tasks\"]} accepted={d[\"accepted_tasks\"]} rate={d[\"acceptance_rate\"]:.3f}')
for r in d['round_metrics']:
    g = r.get('grpo', {})
    print(f'  round {r[\"round_id\"]}: acc={r[\"acceptance_rate\"]:.2f} grpo_updates={g.get(\"num_updates\",0)} flow_pairs={r[\"flow_pairs\"]} scorer_loss={r.get(\"scorer_loss\",0):.4f}')
"
}

run_exp configs/baseline_mini_v2.json   baseline_mini_v2
run_exp configs/no_flow_mini_v2.json    no_flow_mini_v2
run_exp configs/full_system_mini_v2.json full_system_mini_v2

log "=== 三组对比 ==="
python3 -c "
import json
for name in ['baseline_mini_v2', 'no_flow_mini_v2', 'full_system_mini_v2']:
    d = json.load(open(f'runs/{name}/experiment_results.json'))
    rates = [r['acceptance_rate'] for r in d['round_metrics']]
    n = len(rates); xs = list(range(n)); mx = sum(xs)/n; my = sum(rates)/n
    slope = sum((x-mx)*(y-my) for x,y in zip(xs,rates)) / sum((x-mx)**2 for x in xs)
    print(f'{name}: mean={my:.3f} slope={slope:+.4f}/round  {[round(r,2) for r in rates]}')
"
