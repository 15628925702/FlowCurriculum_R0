# EXP-0014 Multisplit Flow Eval Protocol

## 日期

2026-04-26

## 目标

把 thresholded protocol 从单组 fixed scenarios 扩展为 sweep 形式，模拟第一版 deterministic multi-split 检查。

## 配置

`configs/flow_eval_protocol_multisplit.json`

base scenario：

- `guarded_diverse`

sweeps：

- `round1_n8`
- `round2_n8`
- `round1_n12`

## 运行命令

```bash
PYTHONPATH=src python scripts/train_diverse_pipeline.py --config configs/diverse_training_pipeline.json
PYTHONPATH=src python scripts/eval_flow_protocol.py --config configs/flow_eval_protocol_multisplit.json
```

## 结果

Protocol 顶层：

- `passed`: `true`
- `violations`: `[]`
- scenario count：3
- mean coverage entropy delta：0.0
- min frontier pool entropy：约 1.0822
- max frontier pool entropy：约 1.0822
- checkpoint compatibility：3 个 scenario 均 checked 且 compatible

scenario flags：

- `flow_entropy_drop_scenarios`: `[]`
- `low_diversity_scenarios`: `[]`
- `same_bucket_scenarios`: `guarded_diverse_round1_n12`

## 解读

多 split smoke 显示 domain diversity guard 在三个 deterministic variants 下都能避免 coverage entropy drop。

`guarded_diverse_round1_n12` 被标记为 same-bucket：当 `sample_count=12` 时，frontier replay 和 flow-guided 都覆盖相同 domain 分布。这个不作为 failure，因为该 sweep 主要验证 coverage 不下降；但它说明当前 sampler 仍缺少更细粒度的结构差异，后续应设计更原则化的 matching objective。

## 下一步

- 增加 protocol-level checkpoint compatibility 字段
- 增加真正的 seed 维度，而不只是 deterministic config sweep
- 设计 diversity-aware matching 或 OT pairing
