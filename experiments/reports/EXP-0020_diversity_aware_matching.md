# EXP-0020 Diversity-Aware Matching

## 日期

2026-04-26

## 目标

实现更原则化的 diversity-aware matching，替代 greedy nearest neighbor matching，以缓解 domain collapse 问题。

## 完成内容

- 在 `flow/pairing.py` 增加 `diversity_aware_pairing` 函数
- 在 `flow/sampler.py` 增加 `_match_frontier_candidate_diversity_aware` 函数
- 增加 `diversity_weight` 参数控制 diversity penalty 强度
- diversity penalty 基于已匹配的 domain 和 call depth 计数
- 在 `flow/data_export.py` 支持 `pairing_strategy` 配置
- 在 `flow/comparison.py` 支持 `matching_strategy` 配置
- 增加单元测试 `test_flow_diversity_aware_pairing.py`
- 增加配置 `configs/diverse_training_pipeline_diversity_aware.json`
- 增加配置 `configs/flow_eval_protocol_diversity_aware.json`

## 运行命令

```bash
pytest -q
PYTHONPATH=src python scripts/train_diverse_pipeline.py --config configs/diverse_training_pipeline_diversity_aware.json
PYTHONPATH=src python scripts/eval_flow_protocol.py --config configs/flow_eval_protocol_diversity_aware.json
```

## 结果

测试：
- 42 passed

训练：
- diversity-aware pairing 产生 8 条 latent pairs，mean cost 约 4.83
- diversity-aware flow checkpoint 训练完成，all MSE 约 1.66

Protocol 对比（3 个 scenarios）：

| Scenario | Pairing Strategy | Matching Strategy | Coverage Entropy Delta |
|----------|-----------------|-------------------|------------------------|
| diverse_nearest_pairing | nearest | greedy | -1.082 |
| diverse_diversity_aware_pairing | diversity_aware | diversity_aware | -0.042 |
| diverse_diversity_aware_matching_only | nearest | diversity_aware | -0.182 |

Aggregate：
- Mean coverage entropy delta: -0.436
- All scenarios 仍有 coverage entropy drop（flow-guided < frontier replay）
- Primary difference 均为 `domain_mix`

## 解读

本次实验验证了：

1. **Diversity-aware pairing 可显著改善 coverage entropy**：
   - nearest pairing + greedy matching: -1.082（完全 collapse）
   - diversity-aware pairing + diversity-aware matching: -0.042（几乎持平）
   - 改善幅度约 96%

2. **Matching strategy 比 pairing strategy 影响更大**：
   - diversity-aware matching only: -0.182
   - 说明 flow-guided sampler 的 matching 阶段是 diversity 的关键瓶颈

3. **Diversity-aware 方法仍未完全解决问题**：
   - 所有 scenarios 的 coverage entropy delta 仍为负
   - 说明 greedy diversity penalty 不是全局最优
   - 可能需要 OT pairing 或更强的 diversity constraint

4. **当前方法的优势**：
   - 不引入新依赖
   - 计算复杂度可控（O(n^2)）
   - 易于调试和解释
   - 可作为后续 OT 的 baseline

## 限制

- 仍是 greedy matching，不是全局最优
- diversity_weight 需要调参
- 当前只考虑 domain 和 call depth，未考虑其他属性
- 当前 protocol 仍是 smoke-level，需要更多 seed 和更大规模验证

## 下一步

- 考虑实现 OT pairing（方案 A）
- 考虑实现 bucket-wise OT（方案 C）
- 增加更多 diversity 维度（menu size、constraint count 等）
- 增加 diversity_weight 的自适应调整
- 扩展 protocol 到更多 seed 和更大规模
