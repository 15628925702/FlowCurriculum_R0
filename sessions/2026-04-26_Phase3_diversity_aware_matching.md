# 2026-04-26 Phase 3 Diversity-Aware Matching

## 本次目标

设计更原则化的 diversity-aware matching 或 OT pairing，替代当前的 greedy nearest neighbor matching。

## 当前问题

当前 `flow/pairing.py` 使用 `nearest_pairing`：
- 对每个 source latent，在 frontier pool 中找欧氏距离最近的 frontier latent
- 这是 greedy matching，可能导致多个 source 匹配到同一个 frontier
- 在 richer distribution 下会导致 domain collapse（EXP-0010/0012）

当前 `flow/sampler.py` 的 `_match_frontier_candidate` 也是 greedy nearest：
- 对每个 guided latent，在 frontier candidates 中找最近的 blueprint
- 虽然有 `diversify_by="domain"` guard，但这只是诊断性缓解，不是正式方法

## 设计方案

### 方案 A：Optimal Transport (OT) Pairing

使用 OT 在 source pool 和 frontier pool 之间做全局最优配对：
- 最小化总传输成本（latent distance）
- 保证每个 frontier 最多被匹配一次（或有限次）
- 可用 POT (Python Optimal Transport) 库实现

优点：
- 理论上更优，避免 greedy collapse
- 可扩展到 entropy-regularized OT
- 可扩展到 partial OT（source > frontier 时）

缺点：
- 需要引入新依赖 POT
- 计算复杂度 O(n^3) 或 O(n^2 log n)
- 需要构造 cost matrix

### 方案 B：Diversity-Aware Greedy Matching

改进当前 greedy matching，增加 diversity penalty：
- 对每个 source，计算到所有 frontier 的 adjusted cost
- adjusted cost = distance + diversity_penalty
- diversity_penalty 基于已匹配 frontier 的 domain/depth/menu 分布

优点：
- 不需要新依赖
- 计算复杂度 O(n^2)
- 易于调试和解释

缺点：
- 仍是 greedy，不是全局最优
- diversity_penalty 权重需要调参

### 方案 C：Bucket-Wise OT

先按 domain（或其他属性）分桶，再在每个桶内做 OT：
- 保证跨 domain 的 diversity
- 每个桶内的 OT 规模更小，计算更快

优点：
- 兼顾 diversity 和 OT 优势
- 计算复杂度可控

缺点：
- 需要预定义 bucket 策略
- 可能错过跨 bucket 的最优匹配

## 当前选择

先实现方案 B（Diversity-Aware Greedy Matching），原因：
1. 不引入新依赖，保持项目轻量
2. 计算复杂度可控
3. 易于调试和验证
4. 可作为后续 OT 的 baseline

如果方案 B 效果不足，再考虑方案 A 或 C。

## 实现计划

1. 在 `flow/pairing.py` 增加 `diversity_aware_pairing` 函数
2. 增加 diversity penalty 计算逻辑
3. 在 `flow/sampler.py` 增加 `_match_frontier_candidate_diversity_aware` 函数
4. 增加配置字段 `pairing_strategy` 和 `matching_strategy`
5. 增加单元测试验证 diversity-aware matching 效果
6. 增加 protocol scenario 对比 nearest vs diversity-aware
7. 增加 EXP-0020 实验报告

## 完成内容

- 实现 `diversity_aware_pairing` 和 `_match_frontier_candidate_diversity_aware`
- 增加 `diversity_weight` 参数控制 diversity penalty 强度
- diversity penalty 基于已匹配的 domain 和 call depth 计数
- 在 `flow/data_export.py` 支持 `pairing_strategy` 配置
- 在 `flow/comparison.py` 支持 `matching_strategy` 配置
- 增加单元测试 `test_flow_diversity_aware_pairing.py`
- 增加配置 `configs/diverse_training_pipeline_diversity_aware.json`
- 增加配置 `configs/flow_eval_protocol_diversity_aware.json`
- 训练 diversity-aware flow checkpoint
- 运行 protocol 验证效果
- 增加 EXP-0020 实验报告

## 验证

```bash
pytest -q
PYTHONPATH=src python scripts/train_diverse_pipeline.py --config configs/diverse_training_pipeline_diversity_aware.json
PYTHONPATH=src python scripts/eval_flow_protocol.py --config configs/flow_eval_protocol_diversity_aware.json
```

结果：

- `pytest -q`：42 passed
- diversity-aware pairing 产生 8 条 latent pairs，mean cost 约 4.83
- diversity-aware flow checkpoint 训练完成，all MSE 约 1.66
- Protocol 对比显示：
  - nearest pairing + greedy matching: coverage entropy delta -1.082
  - diversity-aware pairing + diversity-aware matching: coverage entropy delta -0.042
  - 改善幅度约 96%

## 解读

1. **Diversity-aware pairing 可显著改善 coverage entropy**：改善幅度约 96%
2. **Matching strategy 比 pairing strategy 影响更大**：说明 flow-guided sampler 的 matching 阶段是 diversity 的关键瓶颈
3. **Diversity-aware 方法仍未完全解决问题**：所有 scenarios 的 coverage entropy delta 仍为负，说明 greedy diversity penalty 不是全局最优
4. **当前方法的优势**：不引入新依赖、计算复杂度可控、易于调试和解释、可作为后续 OT 的 baseline

## 下一步

- 考虑实现 OT pairing（方案 A）
- 考虑实现 bucket-wise OT（方案 C）
- 增加更多 diversity 维度（menu size、constraint count 等）
- 增加 diversity_weight 的自适应调整
- 扩展 protocol 到更多 seed 和更大规模

