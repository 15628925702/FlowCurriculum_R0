# 2026-04-26 Phase 3 Seeded Protocol

## 本次目标

增加真正的 random seed 维度到 flow eval protocol，而不只是 deterministic config sweep。

## 完成内容

- 扩展 `BaselineGenerationConfig` 增加 `random_seed` 字段
- 在 `run_baseline_round` 中使用 seed 初始化随机数生成器
- 在 `_make_task` 中使用随机 domain 选择（当 seed 存在时）
- 新增 `configs/flow_eval_protocol_seeded.json`
- 使用 3 个不同 seed (42, 123, 999) 进行 sweep
- 新增 EXP-0019

## 验证

```bash
pytest -q
PYTHONPATH=src python scripts/eval_flow_protocol.py --config configs/flow_eval_protocol_seeded.json
```

结果：

- `pytest -q`：41 passed
- protocol 生成 3 个 scenario，每个使用不同 seed
- 不同 seed 产生不同的 frontier pool entropy（1.36 到 1.70）
- 不同 seed 产生不同的 primary difference（domain_mix vs same_bucket_mix）

## 注意

当前 seeded protocol 仍是 smoke-level，正式实验需要更多 seed、更大 task count 和统计显著性检验。

## 下一步

- 设计更原则化的 diversity-aware matching 或 OT pairing
- 考虑增加 seed-level 统计分析
- 进一步配置化 synthetic solver 成功率和 error distribution
