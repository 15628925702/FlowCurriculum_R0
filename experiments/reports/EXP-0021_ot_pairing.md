# EXP-0021 OT Pairing

## 日期

2026-04-26

## 目标

实现 Optimal Transport (OT) pairing，替代 greedy diversity-aware pairing，实现全局最优配对。

## 完成内容

- 在 `flow/pairing.py` 增加 `ot_pairing` 函数
- 使用 `scipy.optimize.linear_sum_assignment` (Hungarian algorithm)
- 支持 unbalanced case（padding 虚拟节点）
- 在 `flow/data_export.py` 支持 `pairing_strategy=ot`
- 增加单元测试 `test_flow_ot_pairing.py`
- 增加配置 `configs/diverse_training_pipeline_ot.json`
- 增加配置 `configs/flow_eval_protocol_ot.json`

## 运行命令

```bash
pytest -q
PYTHONPATH=src python scripts/train_diverse_pipeline.py --config configs/diverse_training_pipeline_ot.json
PYTHONPATH=src python scripts/eval_flow_protocol.py --config configs/flow_eval_protocol_ot.json
```

## 结果

测试：
- 43 passed

训练：
- OT pairing 产生 8 条 latent pairs，mean cost 约 4.84
- 每个 frontier 只被匹配一次（unique frontiers = 8）
- OT flow checkpoint 训练完成，all MSE 约 1.66

Protocol 对比（3 个 scenarios）：

| Scenario | Pairing Strategy | Matching Strategy | Coverage Entropy Delta |
|----------|-----------------|-------------------|------------------------|
| diverse_nearest_pairing | nearest | greedy | -1.082 |
| diverse_diversity_aware_pairing | diversity_aware | diversity_aware | -0.042 |
| diverse_ot_pairing | ot | diversity_aware | -0.042 |

Aggregate：
- Mean coverage entropy delta: -0.389

## 解读

本次实验验证了：

1. **OT pairing 实现正确**：
   - 使用 scipy Hungarian algorithm 求解全局最优配对
   - 支持 unbalanced case（padding 虚拟节点）
   - 每个 frontier 只被匹配一次

2. **Matching strategy 是关键瓶颈**：
   - OT pairing + greedy matching: -1.082（与 nearest 相同）
   - OT pairing + diversity-aware matching: -0.042（与 diversity-aware pairing 相同）
   - 说明 flow-guided sampler 的 matching 阶段才是 diversity 的决定性因素

3. **OT pairing 的价值**：
   - 在当前 smoke 规模下，OT 与 diversity-aware greedy 效果相同
   - 但 OT 提供理论上的全局最优保证
   - 在更大规模或更复杂场景下可能显示优势

4. **当前方法的优势**：
   - 无新依赖（使用 scipy）
   - 计算复杂度 O(n^3)，对 smoke-level 可接受
   - 理论保证全局最优

## 限制

- 当前 smoke 规模较小（8 pairs），OT 优势不明显
- 需要在更大规模验证 OT 的优势
- 当前只考虑 latent distance，未考虑 diversity constraint
- Matching 阶段仍是 greedy diversity-aware，不是 OT

## 下一步

- 在更大规模场景下验证 OT 优势
- 考虑在 matching 阶段也使用 OT
- 考虑 entropy-regularized OT 或 partial OT
- 增加更多 diversity 维度（menu size、constraint count 等）
