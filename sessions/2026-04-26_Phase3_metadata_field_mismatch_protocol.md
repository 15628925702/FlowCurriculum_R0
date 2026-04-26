# 2026-04-26 Phase 3 Metadata Field Mismatch Protocol

## 本次目标

扩展 checkpoint metadata-aware protocol，验证能够检测细粒度的 metadata 字段级别 mismatch。

## 完成内容

- 重新训练 smoke scorer/flow checkpoints 以包含 checkpoint_metadata
- 新增 `configs/flow_eval_protocol_metadata_field_mismatch.json`
- 设计三个 scenario 分别测试不同 checkpoint 组合的 metadata mismatch
- 验证 protocol 能在 `checkpoint_metadata` mode 下检测字段级别差异
- 新增 EXP-0018

## 验证

```bash
pytest -q
PYTHONPATH=src python scripts/train_scorer.py --config configs/scorer_smoke.json
PYTHONPATH=src python scripts/train_flow.py --config configs/flow_train_smoke.json
PYTHONPATH=src python scripts/eval_flow_protocol.py --config configs/flow_eval_protocol_metadata_field_mismatch.json
```

结果：

- `pytest -q`：41 passed
- smoke scorer/flow checkpoints 已包含 `checkpoint_metadata`
- protocol `passed=false`（预期行为）
- 所有 scenario `mode=checkpoint_metadata`
- 检测到的 mismatched fields：`run_name`, `training_config_hash`, `provenance_hash`, `input_fingerprints`

## 注意

当前 metadata field mismatch protocol 已经能够检测细粒度字段差异，但仍是 deterministic scenario，不是真正随机 seed protocol。

## 下一步

- 增加真正 seed 维度的 protocol
- 设计更原则化的 diversity-aware matching 或 OT pairing
- 考虑增加更多 checkpoint metadata 字段
