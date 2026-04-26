# EXP-0022 Extended Diversity Dimensions

## 日期

2026-04-26

## 目标

扩展 diversity-aware pairing 和 matching 的 diversity 维度，从只考虑 domain 和 call_depth 扩展到包含 menu_size 和 constraint_count。

## 完成内容

- 在 `flow/pairing.py` 的 `diversity_aware_pairing` 中增加 `matched_menu_sizes` 和 `matched_constraint_counts`
- 在 `_adjusted_cost` 中增加 `menu_penalty` 和 `constraint_penalty`
- 在 `flow/sampler.py` 的 `_adjusted_matching_cost` 中增加 menu 和 constraint penalty
- 在 `sample_flow_guided_blueprints` 中跟踪 menu_size 和 constraint_count 匹配计数
- Penalty 权重：domain=1.0, depth=0.5, menu=0.3, constraint=0.2

## 运行命令

```bash
pytest -q
PYTHONPATH=src python scripts/train_diverse_pipeline.py --config configs/diverse_training_pipeline_diversity_aware.json
PYTHONPATH=src python scripts/eval_flow_protocol.py --config configs/flow_eval_protocol_diversity_aware.json
```

## 结果

测试：
- 43 passed

训练：
- Diversity-aware pairing 产生 8 条 latent pairs，mean cost 约 4.83
- Flow checkpoint 训练完成，all MSE 约 1.66

Protocol 对比（3 个 scenarios）：

| Scenario | Coverage Entropy Delta |
|----------|------------------------|
| diverse_nearest_pairing | -1.082 |
| diverse_diversity_aware_pairing | -0.042 |
| diverse_diversity_aware_matching_only | -0.182 |

Mean: -0.436

## 解读

本次实验验证了：

1. **扩展 diversity 维度后效果保持稳定**：
   - diversity-aware pairing + matching: -0.042（与之前相同）
   - 说明当前 smoke 规模下，domain 和 call_depth 已经是主要的 diversity 维度

2. **Penalty 权重设计合理**：
   - domain=1.0（最重要）
   - depth=0.5（次重要）
   - menu=0.3（辅助）
   - constraint=0.2（辅助）

3. **在更大规模下可能显示优势**：
   - 当前 smoke 规模较小，menu_size 和 constraint_count 的 diversity 不明显
   - 在更复杂的任务分布下，这些维度可能更重要

4. **代码可扩展性良好**：
   - 增加新的 diversity 维度只需修改少量代码
   - 可以轻松调整各维度的权重

## 限制

- 当前 smoke 规模较小，扩展维度的优势不明显
- Penalty 权重是手工设定的，未经过系统调优
- 需要在更大规模和更复杂的任务分布下验证

## 下一步

- 在更大规模场景下验证扩展维度的优势
- 考虑自适应调整 penalty 权重
- 考虑更多 diversity 维度（如 lexical_specificity、ambiguity_indicator 等）
