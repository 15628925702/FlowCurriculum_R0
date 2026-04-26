# EXP-0013 Thresholded Flow Eval Protocol

## 日期

2026-04-26

## 目标

让 flow eval protocol 不只输出指标和 flags，还能根据 scenario-level criteria 给出明确 pass/fail。

## 配置

`configs/flow_eval_protocol_smoke.json`

新增 criteria 示例：

- `min_frontier_pool_entropy`
- `min_coverage_entropy_delta`
- `require_primary_difference_not_same_bucket`

## 运行命令

```bash
PYTHONPATH=src python scripts/eval_flow_protocol.py --config configs/flow_eval_protocol_smoke.json
```

## 结果

Protocol 顶层：

- `passed`: `true`
- `violations`: `[]`
- scenario count：4

关键 scenario：

- `base_smoke`：criteria passed，仅要求最低 frontier pool entropy 为 0.0
- `diverse_smoke`：criteria passed，frontier pool entropy 约 1.082
- `diverse_retrained`：criteria passed，frontier pool entropy 约 1.082
- `diverse_retrained_diverse_flow`：criteria passed，coverage entropy delta 为 0.0，primary difference 不是 `same_bucket_mix`

## 解读

当前 thresholded protocol 仍是 smoke protocol。它的价值是把“是否满足当前工程验收”变成机器可读字段，而不是靠人工读 summary。

这不意味着 flow-guided 方法已经成立。当前通过依赖 sampler-level domain guard，后续仍需要多 split / 多 seed scenarios，以及更原则化的 matching objective。

## 下一步

- 增加多 split / 多 seed protocol scenarios
- 增加 protocol-level checkpoint compatibility 字段
- 设计 diversity-aware matching 或 OT pairing
