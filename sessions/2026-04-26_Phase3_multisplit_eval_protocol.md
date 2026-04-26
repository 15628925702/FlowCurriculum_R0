# 2026-04-26 Phase 3 Multisplit Eval Protocol

## 本次目标

给 flow eval protocol 增加 scenario sweeps，形成第一版 deterministic multisplit smoke。

## 完成内容

- `flow.eval_protocol` 增加 `expand_protocol_scenarios`
- scenario 支持 `sweeps`
- 新增 `configs/flow_eval_protocol_multisplit.json`
- 新增 EXP-0014
- 测试扩展到 32 个

## 验证

```bash
pytest -q
PYTHONPATH=src python scripts/train_diverse_pipeline.py --config configs/diverse_training_pipeline.json
PYTHONPATH=src python scripts/eval_flow_protocol.py --config configs/flow_eval_protocol_multisplit.json
```

结果：

- `pytest -q`：32 passed
- multisplit protocol `passed=true`
- `violations=[]`
- `flow_entropy_drop_scenarios=[]`
- `low_diversity_scenarios=[]`
- `same_bucket_scenarios=["guarded_diverse_round1_n12"]`

## 注意

当前 multisplit 是 deterministic config sweep，不是真正随机 seed。`round1_n12` 的 same-bucket flag 说明当 sample count 覆盖完整 domain cycle 时，flow-guided 与 replay 的 domain 分布会相同，后续需要更细粒度的 structural matching 指标。

## 下一步

- 增加 protocol-level checkpoint compatibility 字段
- 设计更原则化的 diversity-aware matching
- 增加真正 seed 维度
