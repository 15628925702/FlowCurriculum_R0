# 2026-04-26 Phase 3 Checkpoint Compatibility

## 本次目标

让 flow eval protocol 显式检查 scenario 使用的 scorer / flow checkpoint 是否匹配预期路径。

## 完成内容

- `flow.eval_protocol` 增加 `evaluate_checkpoint_compatibility`
- scenario 支持 `expected_checkpoints`
- criteria 支持 `require_checkpoint_compatibility`
- smoke protocol retrained scenarios 增加 checkpoint compatibility 检查
- multisplit protocol 增加 checkpoint compatibility 检查
- 新增 EXP-0015
- 测试扩展到 34 个

## 验证

```bash
pytest -q
PYTHONPATH=src python scripts/eval_flow_protocol.py --config configs/flow_eval_protocol_smoke.json
PYTHONPATH=src python scripts/eval_flow_protocol.py --config configs/flow_eval_protocol_multisplit.json
```

结果：

- `pytest -q`：34 passed
- smoke retrained scenarios checkpoint compatibility checked 且 compatible
- multisplit scenarios checkpoint compatibility checked 且 compatible

## 注意

当前 compatibility 是路径级检查，不是 checkpoint metadata 或训练数据 fingerprint 检查。

## 下一步

- 把 checkpoint metadata 写入 scorer / flow checkpoint
- 增加训练数据 fingerprint 或 config hash
- 设计更原则化的 diversity-aware matching
