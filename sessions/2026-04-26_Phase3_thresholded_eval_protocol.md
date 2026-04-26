# 2026-04-26 Phase 3 Thresholded Eval Protocol

## 本次目标

给 flow eval protocol 增加 scenario-level criteria 和 protocol-level pass/fail 输出。

## 完成内容

- `flow.eval_protocol` 增加 `evaluate_scenario_criteria`
- `flow.eval_protocol` 增加 `assess_protocol_results`
- protocol summary 顶层输出：
  - `passed`
  - `violations`
- scenario summary 输出：
  - `criteria`
  - `criteria_result`
- `configs/flow_eval_protocol_smoke.json` 增加 smoke thresholds
- 新增 EXP-0013
- 测试扩展到 30 个

## 验证

```bash
pytest -q
PYTHONPATH=src python scripts/eval_flow_protocol.py --config configs/flow_eval_protocol_smoke.json
```

结果：

- `pytest -q`：30 passed
- protocol `passed=true`
- protocol `violations=[]`

## 注意

当前 criteria 只是 smoke-level 工程验收，不是正式 benchmark 标准。后续需要多 split / 多 seed scenarios 才能减少偶然性。

## 下一步

- 增加多 split / 多 seed protocol scenarios
- 增加 checkpoint compatibility 字段
- 设计更原则化的 diversity-aware matching
