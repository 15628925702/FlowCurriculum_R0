# 2026-04-26 Phase 3 Checkpoint Metadata Guardrail Boundary

## 本次目标

验证 metadata-aware compatibility 的一个工程边界：如果 expected checkpoint 本身没有 metadata，protocol 是否会明确回退到 `path` 模式，并给出部分匹配 / 部分错配的诊断。

## 完成内容

- 新增 `configs/flow_eval_protocol_checkpoint_metadata_guardrail.json`
- 新增单元测试，覆盖 partial metadata mismatch 的纯函数分支
- 新增 EXP-0017 报告

## 验证

```bash
pytest -q tests/test_flow_eval_protocol.py tests/test_diverse_pipeline_config.py
PYTHONPATH=src python scripts/eval_flow_protocol.py --config configs/flow_eval_protocol_checkpoint_metadata_guardrail.json
```

结果：

- 聚焦测试通过
- guardrail boundary protocol `passed=false`
- `checkpoint_compatibility.mode=path`
- `matched_fields=["scorer_checkpoint.path"]`
- `mismatched_fields=["flow_checkpoint.path"]`

## 注意

这条 smoke 证明的是 fallback 规则，而不是完整的 file-level metadata mismatch。

原因是：

- `artifacts/flow/smoke_linear_velocity.json` 当前没有 metadata
- 只要 expected / actual 任一侧缺 metadata，protocol 就必须回退到 `path`

## 下一步

- 若要做真实 artifact 级 metadata mismatch smoke，需要先补齐旧 smoke checkpoint 的 metadata
- 否则继续用单元测试覆盖纯 metadata mismatch 分支
- 再继续推进真正 seed 维度
