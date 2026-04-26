# 2026-04-26 Phase 3 Diverse Retraining Guard

## 本次目标

继续处理 EXP-0011 暴露的 flow-guided domain collapse：先不换 MLP / OT，而是在 richer distribution 上重训 scorer/flow checkpoint，并增加低风险 sampler-level diversity guard。

## 完成内容

- scorer data export / train 逻辑下沉为可复用模块
- flow pair / training records / train 逻辑下沉为可复用模块
- 新增 `scripts/train_diverse_pipeline.py`
- 新增 `configs/diverse_training_pipeline.json`
- diverse scorer checkpoint 可训练
- diverse flow checkpoint 可训练
- `flow_guided` sampler 支持 `flow_guided_diversify_by="domain"`
- flow eval protocol 增加：
  - `diverse_retrained`
  - `diverse_retrained_diverse_flow`
- 新增 EXP-0012

## 验证

```bash
pytest -q
PYTHONPATH=src python scripts/train_diverse_pipeline.py --config configs/diverse_training_pipeline.json
PYTHONPATH=src python scripts/eval_flow_protocol.py --config configs/flow_eval_protocol_smoke.json
```

结果：

- `pytest -q`：28 passed
- diverse scorer eval rank correlation：约 0.824
- diverse flow all MSE：约 1.077
- `diverse_retrained` 仍触发 flow entropy drop
- `diverse_retrained_diverse_flow` coverage entropy delta 为 0.0，不再触发 flow entropy drop

## 当前进度估计

对照 `/root/方案2/设计文档/FlowCurriculum_R0_Blueprint.pdf`：

- 工程执行计划完成度：约 42%
- 论文级方案完成度：约 29%

## 注意

`flow_guided_diversify_by="domain"` 是 sampler-level guard，用于诊断和稳定 comparison，不是正式 flow 方法结论。后续仍应推进更原则化的 diversity-aware matching、OT pairing 或 decoder 约束。

## 下一步

- 给 protocol 增加 pass/fail thresholds
- 增加多 split / 多 seed scenarios
- 设计更原则化的 matching objective
