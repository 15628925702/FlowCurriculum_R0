# 2026-04-26 Phase 3 Flow Eval Protocol

## 本次目标

把 flow eval 从单次 sampler comparison 推进到可重复 protocol scaffold。

## 完成内容

- 将 sampler comparison 核心逻辑下沉为 `flow.comparison`
- 增加 `flow.eval_protocol`
- 增加 `scripts/eval_flow_protocol.py`
- 增加 `configs/flow_eval_protocol_smoke.json`
- protocol 支持多个 scenario，并输出 aggregate 与 scenario flags
- 新增 EXP-0011 报告
- 测试扩展到 26 个

## 验证

```bash
pytest -q
PYTHONPATH=src python scripts/eval_flow_protocol.py --config configs/flow_eval_protocol_smoke.json
```

结果：

- `pytest -q`：26 passed
- protocol scenario count：2
- `base_smoke` 被标记为 low diversity 和 same bucket
- `diverse_smoke` 被标记为 flow entropy drop

## 当前进度估计

对照 `/root/方案2/设计文档/FlowCurriculum_R0_Blueprint.pdf`：

- 工程执行计划完成度：约 40%
- 论文级方案完成度：约 28%

原因：当前已有可运行、可测试、可追溯、可诊断的 Phase 0-3 scaffold；但正式 Tool-R0 Generator/Solver/Verifier、MLP flow、OT pairing、严格主实验和论文图仍未实现。

## 下一步

- 用 richer synthetic distribution 重新导出 scorer/flow 数据并重训 checkpoint
- 给 protocol 增加 checkpoint compatibility 和阈值化验收字段
- 扩展多 split / 多 seed scenarios
