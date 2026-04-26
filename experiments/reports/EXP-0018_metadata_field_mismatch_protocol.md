# EXP-0018 Metadata Field Mismatch Protocol

## 日期

2026-04-26

## 目标

验证 checkpoint metadata-aware protocol 能够检测细粒度的 metadata 字段级别 mismatch，而不只是路径级别的错配。

## 配置

`configs/flow_eval_protocol_metadata_field_mismatch.json`

包含三个 scenario，分别测试：

1. `training_config_hash_mismatch`: expected scorer 为 diverse，actual 为 smoke
2. `provenance_hash_mismatch`: expected flow 为 smoke，actual 为 diverse
3. `input_fingerprints_mismatch`: expected scorer 为 smoke，actual 为 diverse

所有 scenario 都要求：
- `require_checkpoint_compatibility: true`
- `require_checkpoint_metadata_mode: true`

## 运行命令

```bash
PYTHONPATH=src python scripts/train_scorer.py --config configs/scorer_smoke.json
PYTHONPATH=src python scripts/train_flow.py --config configs/flow_train_smoke.json
PYTHONPATH=src python scripts/eval_flow_protocol.py --config configs/flow_eval_protocol_metadata_field_mismatch.json
```

## 结果

Protocol 顶层：
- `passed`: `false`
- `violations`: 3 (每个 scenario 一个)

所有三个 scenario：
- `mode`: `checkpoint_metadata` ✓
- `compatible`: `false` ✓
- 检测到的 mismatched fields：
  - `run_name`
  - `training_config_hash`
  - `provenance_hash`
  - `input_fingerprints`

## 解读

本次实验验证了 checkpoint metadata-aware compatibility protocol 已经能够：

1. **优先使用 checkpoint 内部 metadata 进行比较**（而不是回退到路径比较）
2. **检测细粒度的字段级别 mismatch**（不只是整体路径错配）
3. **准确报告具体哪些字段不匹配**

这为后续更严格的 checkpoint provenance tracking 和 reproducibility protocol 奠定了基础。

当前 metadata 字段包括：
- `artifact_family`: checkpoint 类型标识
- `run_name`: 训练 run 名称
- `training_config_hash`: 训练配置的 SHA256 hash
- `provenance_hash`: 综合 provenance 信息的 hash
- `input_fingerprints`: 训练输入文件的 SHA256 fingerprints

## 下一步

- 增加真正 seed 维度的 protocol（不只是 deterministic config sweep）
- 设计更原则化的 diversity-aware matching 或 OT pairing
- 考虑增加 checkpoint metadata 的更多字段（如 training timestamp、model architecture hash）
