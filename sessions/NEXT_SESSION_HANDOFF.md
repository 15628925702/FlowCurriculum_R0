# FlowCurriculum-R0 新对话交接文档

**创建时间**：2026-04-29 20:00

---

## 给新对话的提示词

复制以下内容作为新对话的开场：

---

我在做 FlowCurriculum-R0 项目，目录在 `/root/flowcurriculum-r0`。

**当前状态**：三组 500-task 实验已跑完，但发现核心 bug 导致结果无效，bug 已修复，需要重跑实验。

**请先读这两个文件了解背景**：
1. `sessions/HANDOFF.md` — 当前交接说明，包含 bug 描述和修复情况
2. `management/NEXT_ACTIONS.md` — 下一步行动清单

**然后执行以下任务**：

### 第一步：跑 mini_v2 验证（约 30-40 分钟）

```bash
cd /root/flowcurriculum-r0
python scripts/run_flowcurriculum_complete.py --config configs/baseline_mini_v2.json
python scripts/run_flowcurriculum_complete.py --config configs/no_flow_mini_v2.json
python scripts/run_flowcurriculum_complete.py --config configs/full_system_mini_v2.json
```

验收标准：
- full_system 的 `scorer_loss` 不卡在 0.1（应在变化）
- full_system 的 `flow_pairs` > 0（第 2 轮起）
- full_system 后期 acceptance_rate 趋势 ≥ baseline

### 第二步：分析 mini_v2 结果

```bash
cd /root/flowcurriculum-r0
python3 -c "
import json
for name in ['baseline_mini_v2', 'no_flow_mini_v2', 'full_system_mini_v2']:
    with open(f'runs/{name}/experiment_results.json') as f:
        d = json.load(f)
    rates = [r['acceptance_rate'] for r in d['round_metrics']]
    mean = sum(rates)/len(rates)
    n = len(rates)
    xs = list(range(n))
    mean_x = sum(xs)/n
    slope = sum((x-mean_x)*(y-mean) for x,y in zip(xs,rates)) / sum((x-mean_x)**2 for x in xs)
    print(f'{name}: mean={mean:.3f} slope={slope:+.4f}')
    for r in d['round_metrics']:
        g = r.get('grpo', {})
        print(f'  round {r[\"round_id\"]}: acc={r[\"acceptance_rate\"]:.2f} flow_pairs={r[\"flow_pairs\"]} scorer_loss={r.get(\"scorer_loss\",0):.4f}')
"
```

### 第三步：如果 mini_v2 趋势正确，跑全量实验

```bash
cd /root/flowcurriculum-r0
bash run_all_experiments.sh
```

---

## 关键背景

### 已修复的 Bug

**文件**：`src/flowcurriculum_r0/baseline/flowcurriculum_complete.py`

1. `all_entries` 替代 `accepted_entries` 用于 pool 构建（含所有任务，不只是成功的）
2. `1 - pass@k` 作为难度信号传给 `build_pools`（pass@k 低 = frontier，高 = source）
3. scorer 用 MSE 对 pass@k 监督训练，不再用 ranking loss

### 无效的旧结果（不可用）

| 实验 | 旧结果 | 原因 |
|------|--------|------|
| baseline_500 | 67.8% | failure_rate=0.0, temperature=0.3 |
| no_flow_500 | 69.0% | 同上 |
| full_system_500 | 64.6% | 同上 + pool/scorer bug |

### 配置文件状态

已修复的配置（可直接用）：
- `configs/baseline_500.json`
- `configs/no_flow_500.json`
- `configs/full_system_500.json`
- `configs/baseline_mini_v2.json`
- `configs/no_flow_mini_v2.json`
- `configs/full_system_mini_v2.json`

### 预期正确结果

修复后，预期趋势：
- full_system acceptance_rate 后期 > no_flow > baseline
- full_system scorer_loss 持续下降（不卡在 0.1）
- full_system flow_pairs 随轮次增长

---

## 文档体系

| 文件 | 用途 |
|------|------|
| `sessions/HANDOFF.md` | 当前交接说明 |
| `management/NEXT_ACTIONS.md` | 下一步行动清单 |
| `management/PROJECT_STATUS.md` | 项目状态 |
| `实验指令.md` | 实验运行指令 |
| `FINAL.md` | 项目总结（含 bug 记录） |
| `experiments/EXPERIMENT_INDEX.md` | 实验历史索引 |
