# 2026-04-26 Phase 3 Checkpoint Guardrail Failure

## 本次目标

验证 checkpoint metadata-aware protocol 不仅能在正确配置下通过，还能在 expected checkpoint 与 actual checkpoint 错配时稳定失败，并输出可解释的 mismatch 诊断。

## 完成内容

- `flow.eval_protocol` 增加：
  - `mismatched_fields`
  - `checkpoint_results`
  - `require_checkpoint_metadata_mode` criteria
- 新增 `configs/flow_eval_protocol_checkpoint_guardrail.json`
- 新增 protocol / config 回归测试
- 新增 EXP-0016 报告

## 验证

```bash
pytest -q tests/test_flow_eval_protocol.py tests/test_diverse_pipeline_config.py
PYTHONPATH=src python scripts/eval_flow_protocol.py --config configs/flow_eval_protocol_checkpoint_guardrail.json
```

结果：

- 聚焦测试通过
- guardrail protocol `passed=false`
- violation 同时覆盖：
  - `require_checkpoint_compatibility`
  - `require_checkpoint_metadata_mode`
- `checkpoint_compatibility.mismatched_fields` 返回：
  - `scorer_checkpoint.path`
  - `flow_checkpoint.path`

## 注意

这条 negative smoke 当前验证的是“expected smoke checkpoint vs actual diverse checkpoint”的路径错配与 metadata mode 不满足。

还没有覆盖：

- 路径相同但 metadata / fingerprint 被篡改的 scenario
- 更细粒度的 per-field fingerprint mismatch protocol case

## 下一步

- 增加 metadata mismatch / fingerprint mismatch 的更细 failure case
- 扩展真正 seed 维度
- 再推进更原则化 matching
