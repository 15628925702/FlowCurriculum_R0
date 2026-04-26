# EXP-0019 Seeded Protocol

## 日期

2026-04-26

## 目标

增加真正的 random seed 维度到 flow eval protocol，而不只是 deterministic config sweep。

## 完成内容

- 扩展 `BaselineGenerationConfig` 增加 `random_seed` 字段
- 在 `run_baseline_round` 中使用 seed 初始化随机数生成器
- 在 `_make_task` 中使用随机 domain 选择（当 seed 存在时）
- 新增 `configs/flow_eval_protocol_seeded.json`
- 使用 3 个不同 seed (42, 123, 999) 进行 sweep

## 运行命令

```bash
PYTHONPATH=src python scripts/eval_flow_protocol.py --config configs/flow_eval_protocol_seeded.json
```

## 结果

Protocol 顶层：
- `passed`: `false` (预期，因为有 same_bucket_mix)
- `scenario_count`: 3

不同 seed 产生不同结果：

| Seed | Frontier Pool Entropy | Coverage Entropy Delta | Primary Difference |
|------|----------------------|------------------------|-------------------|
| 42   | 1.7025              | 0.0000                | domain_mix        |
| 123  | 1.3600              | 0.0000                | same_bucket_mix   |
| 999  | 1.4660              | 0.0000                | same_bucket_mix   |

Aggregate：
- Min frontier pool entropy: 1.3600
- Max frontier pool entropy: 1.7025
- Primary difference counts: `domain_mix=1`, `same_bucket_mix=2`

## 解读

本次实验验证了：

1. **Random seed 维度已生效**：不同 seed 产生不同的 baseline task distribution
2. **Frontier pool diversity 受 seed 影响**：entropy 从 1.36 到 1.70
3. **Sampler comparison 结果受 seed 影响**：primary difference 在不同 seed 下不同
4. **Protocol 可以聚合多个 seed 的结果**：提供 min/max/mean 统计

这为后续更严格的实验协议奠定了基础。当前仍是 smoke-level seed sweep，正式实验需要：
- 更多 seed 数量（如 5-10 个）
- 更大的 task count 和 round count
- 统计显著性检验

## 下一步

- 增加更多 seed 到 protocol
- 设计更原则化的 diversity-aware matching 或 OT pairing
- 考虑增加 seed-level 统计分析（如 variance、confidence interval）
