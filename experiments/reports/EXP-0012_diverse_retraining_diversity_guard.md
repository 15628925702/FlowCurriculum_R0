# EXP-0012 Diverse Retraining And Flow Diversity Guard

## 日期

2026-04-26

## 目标

延续 EXP-0011 暴露的问题：`diverse_smoke` 和 `diverse_retrained` 中 flow-guided sampler 会集中到单一 frontier domain，导致 coverage entropy drop。

本次验证两件事：

- richer synthetic distribution 下 scorer / flow checkpoint 能否稳定重训
- sampler-level `flow_guided_diversify_by="domain"` 是否能缓解 domain collapse

## 配置

- `configs/diverse_training_pipeline.json`
- `configs/flow_eval_protocol_smoke.json`

新增 protocol scenario：

- `diverse_retrained`
- `diverse_retrained_diverse_flow`

## 运行命令

```bash
PYTHONPATH=src python scripts/train_diverse_pipeline.py --config configs/diverse_training_pipeline.json
PYTHONPATH=src python scripts/eval_flow_protocol.py --config configs/flow_eval_protocol_smoke.json
```

## 训练结果

diverse scorer：

- features：72
- labels：54
- eval MSE：约 0.1099
- eval rank correlation：约 0.8242

diverse flow：

- latent pairs：8
- training records：32
- all MSE：约 1.0774
- eval MSE：约 1.7590
- checkpoint：`artifacts/flow/diverse_linear_velocity.json`

## Protocol 结果

`diverse_retrained`：

- frontier replay coverage entropy：约 1.0822
- flow-guided coverage entropy：-0.0
- coverage entropy delta：约 -1.0822
- flow-guided domains：`research` x8
- flag：`flow_entropy_drop`

`diverse_retrained_diverse_flow`：

- `flow_guided_diversify_by`: `domain`
- frontier replay coverage entropy：约 1.0822
- flow-guided coverage entropy：约 1.0822
- coverage entropy delta：0.0
- flow-guided domains：`calendar` x3, `finance` x2, `research` x3
- 不再触发 `flow_entropy_drop`
- criteria result：passed

Protocol 顶层：

- `passed`: `true`
- `violations`: `[]`

## 解读

重训 diverse checkpoint 后，flow-guided 仍会偏向单一 domain，说明问题不只是旧 checkpoint mismatch，也和 nearest frontier matching 的贪心选择有关。

`flow_guided_diversify_by="domain"` 是一个低风险 sampler-level diversity guard。它能在当前 scaffold 中消除 domain collapse，但它不是正式方法结论，后续仍应推进更原则化的 diversity-aware matching、OT pairing 或 decoder 约束。

## 下一步

- 扩展多 split / 多 seed scenarios
- 设计比 domain guard 更原则化的 frontier matching objective
