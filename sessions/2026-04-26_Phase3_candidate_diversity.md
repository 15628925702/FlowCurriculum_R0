# 2026-04-26 Phase 3 Candidate Diversity

## 本次目标

推进 FlowCurriculum-R0 从单一 smoke comparison 进入 richer candidate diversity scaffold。

## 完成内容

- baseline synthetic task generation 增加 `BaselineGenerationConfig`
- `run_baseline.py`、`run_flow_curriculum.py`、`compare_samplers.py` 支持读取 `baseline_generation`
- 新增 `configs/sampler_compare_diverse.json`
- `frontier_replay` 支持可选 `frontier_replay_diversify_by="domain"`
- sampler comparison summary 增加：
  - pool diversity
  - domain / call depth / menu size distributions
  - sampler difference explanation
- 新增 EXP-0010 报告
- 测试扩展到 25 个

## 验证

```bash
pytest -q
PYTHONPATH=src python scripts/compare_samplers.py --config configs/sampler_compare_smoke.json
PYTHONPATH=src python scripts/compare_samplers.py --config configs/sampler_compare_diverse.json
```

结果：

- `pytest -q`：25 passed
- old smoke comparison 仍保持 single-domain calendar 行为
- diverse comparison 中 frontier pool 覆盖 `calendar/logistics/travel` 和 call depth `1/3`
- difference explanation 给出 `primary_difference=domain_mix`

## 注意

本次结果不能作为 flow-guided 优势结论。当前 richer distribution 使用的是 smoke scorer/flow checkpoint，flow-guided 集中到 `travel/depth=3` 更适合作为 checkpoint mismatch 和 nearest matching 的诊断信号。

## 下一步

- 增加严格 flow eval protocol
- 用 richer distribution 重训 scorer/flow 或至少增加 checkpoint compatibility 检查
- 将 sampler comparison 固化为可复现实验协议
