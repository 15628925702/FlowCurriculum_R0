# EXP-0015 Checkpoint Compatibility Protocol

## 日期

2026-04-26

## 目标

让 flow eval protocol 能明确检查 scenario 使用的 scorer / flow checkpoint 是否与预期训练产物一致，并优先基于 checkpoint 内部 provenance 做校验。

## 配置

- `configs/flow_eval_protocol_smoke.json`
- `configs/flow_eval_protocol_multisplit.json`

新增字段：

- `expected_checkpoints.scorer_checkpoint`
- `expected_checkpoints.flow_checkpoint`
- `criteria.require_checkpoint_compatibility`

## 运行命令

```bash
PYTHONPATH=src python scripts/eval_flow_protocol.py --config configs/flow_eval_protocol_smoke.json
PYTHONPATH=src python scripts/eval_flow_protocol.py --config configs/flow_eval_protocol_multisplit.json
```

## 结果

`flow_eval_protocol_smoke`：

- `diverse_retrained`：checkpoint compatibility checked，compatible，mode=`checkpoint_metadata`
- `diverse_retrained_diverse_flow`：checkpoint compatibility checked，compatible，mode=`checkpoint_metadata`
- protocol `passed=true`
- `violations=[]`

`flow_eval_protocol_multisplit`：

- 3 个 guarded diverse sweep scenario 均 checked，compatible，mode=`checkpoint_metadata`
- protocol `passed=true`
- `violations=[]`

checkpoint metadata 当前包含：

- `run_name`
- `training_config`
- `training_config_hash`
- `input_fingerprints`
- `provenance_hash`

## 解读

这一步避免了 richer distribution evaluation 意外使用旧 smoke checkpoint。当前 protocol 会优先比较 checkpoint 内部 metadata：`artifact_family`、`run_name`、`training_config_hash`、`provenance_hash` 和 `input_fingerprints`；只有 metadata 缺失时才回退到路径级 compatibility。

## 下一步

- 增加 metadata mismatch / fingerprint mismatch 的 failure case
- 增加真正 seed 维度，而不只是 deterministic sweep
- 设计更原则化的 diversity-aware matching
