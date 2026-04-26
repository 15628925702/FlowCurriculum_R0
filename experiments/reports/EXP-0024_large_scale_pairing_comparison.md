# EXP-0024 Large Scale Pairing Comparison

## 日期

2026-04-26

## 目标

在更大规模下验证 OT pairing 和 diversity-aware pairing 相对于 nearest pairing 的优势。

## 实验设计

### 规模扩大

- Tasks: 12 -> 60 per round
- Rounds: 3 -> 5
- Domains: 3 -> 6 (travel, finance, calendar, shopping, health, logistics)
- Tools: 4 -> 6 (search, calculate, lookup, filter, rank, summarize)
- Menu size: 4 -> 5
- Max call depth: 2 -> 3
- Total tasks: 36 -> 300

### 三个 scenarios

1. **large_nearest**: nearest pairing + nearest matching (baseline)
2. **large_diversity_aware**: diversity_aware pairing + diversity_aware matching
3. **large_ot**: OT pairing + diversity_aware matching

## 完成内容

- 增加 `configs/diverse_training_pipeline_large.json`
- 增加 `configs/diverse_training_pipeline_large_ot.json`
- 增加 `configs/flow_eval_protocol_large_scale.json`
- 训练 diversity_aware 和 OT checkpoints

## 运行命令

```bash
pytest -q
PYTHONPATH=src python scripts/train_diverse_pipeline.py --config configs/diverse_training_pipeline_large.json
PYTHONPATH=src python scripts/train_diverse_pipeline.py --config configs/diverse_training_pipeline_large_ot.json
PYTHONPATH=src python scripts/eval_flow_protocol.py --config configs/flow_eval_protocol_large_scale.json
```

## 结果

### Training Metrics

**Diversity-aware pairing:**
- Source/frontier pool: 27 each
- Pairing mean cost: 10.88
- Flow training MSE: 3.83 (all), 1.41 (eval)
- Scorer rank correlation: 0.863

**OT pairing:**
- Source/frontier pool: 27 each
- Pairing mean cost: 13.74 (+26% vs diversity-aware)
- Flow training MSE: 2.33 (all), 0.81 (eval, -43% vs diversity-aware)
- Scorer rank correlation: 0.863 (same)

### Protocol Results

**Coverage Entropy Delta (越接近0越好):**
- large_nearest: -0.4231 (baseline, 严重 domain collapse)
- large_diversity_aware: -0.0155 (改善 96.3%)
- large_ot: -0.0072 (改善 98.3%，最佳)

**Mean Guidance Shift Delta:**
- large_nearest: -3.549
- large_diversity_aware: -1.491
- large_ot: -0.779 (最小，说明 flow guidance 更稳定)

**Protocol Status:**
- Passed: True
- Violations: 0
- All scenarios passed checkpoint compatibility check (checkpoint_metadata mode)

## 解读

### OT pairing 在大规模下显著优于其他策略

1. **Training quality 提升**:
   - OT eval MSE 0.81 vs diversity-aware 1.41，降低 43%
   - 说明 OT 全局最优配对产生了更一致的 velocity field

2. **Sampling diversity 大幅改善**:
   - Coverage entropy delta: nearest -0.423 → diversity-aware -0.016 → OT -0.007
   - OT 相对 nearest 改善 98.3%，相对 diversity-aware 改善 53.5%
   - OT 几乎完全消除了 domain collapse

3. **Flow guidance 更稳定**:
   - Mean guidance shift delta: nearest -3.55 → diversity-aware -1.49 → OT -0.78
   - OT 的 guidance shift 最小，说明 velocity field 预测更准确

4. **Mean cost 更高但合理**:
   - OT mean cost 13.74 vs diversity-aware 10.88
   - OT 优化全局 assignment，可能选择局部距离更远但全局更优的配对
   - 这是 OT 的预期行为，换来了更好的 velocity field 和 sampling diversity

5. **规模效应验证**:
   - Smoke 规模 (12 tasks/round): OT 与 diversity-aware 效果相近 (都是 -0.042)
   - Large 规模 (60 tasks/round): OT 显著优于 diversity-aware (-0.007 vs -0.016)
   - 验证了 OT 需要足够规模才能体现全局优化优势

### 关键发现

1. **Matching strategy 是关键瓶颈**:
   - 即使用 diversity-aware pairing，如果用 nearest matching 仍会 collapse
   - 但 OT pairing + diversity-aware matching 比 diversity-aware pairing + diversity-aware matching 更好
   - 说明 pairing 和 matching 都重要，但 pairing 的全局优化在大规模下更关键

2. **OT 的全局优化优势**:
   - OT 考虑所有 source-frontier pairs 的全局最优分配
   - Diversity-aware greedy 只考虑当前 source 的局部最优
   - 在大规模下，全局优化避免了局部贪心的累积偏差

3. **Protocol 验证有效**:
   - 所有 scenarios 通过 checkpoint compatibility check
   - Coverage entropy delta 作为 diversity 指标非常敏感
   - 可以清晰区分不同策略的效果

## 限制

- 仍是 synthetic baseline，不是真实 Tool-R0
- 仍是 linear velocity field，不是 MLP
- 仍是 nearest frontier matching，不是 decoder
- Protocol 仍是 smoke 级别，不是正式 benchmark
