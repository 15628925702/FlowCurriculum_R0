# EXP-0017 Checkpoint Metadata Guardrail Boundary

## 日期

2026-04-26

## 目标

验证一类更接近真实问题的边界情况：scenario 的 actual checkpoint 带有 metadata，但 expected checkpoint 仍是旧 artifact，因此 protocol 无法进入 `checkpoint_metadata` 模式，只能回退到 `path` 模式并失败。

## 配置

`configs/flow_eval_protocol_checkpoint_metadata_guardrail.json`

关键设置：

- actual scorer checkpoint：`artifacts/scorer/diverse_linear_scorer.json`
- actual flow checkpoint：`artifacts/flow/diverse_linear_velocity.json`
- expected scorer checkpoint：`artifacts/scorer/diverse_linear_scorer.json`
- expected flow checkpoint：`artifacts/flow/smoke_linear_velocity.json`

## 运行命令

```bash
PYTHONPATH=src python scripts/eval_flow_protocol.py --config configs/flow_eval_protocol_checkpoint_metadata_guardrail.json
```

## 结果

protocol 顶层：

- `passed=false`
- `violations=2`

scenario：

- `checkpoint_compatibility.compatible=false`
- `checkpoint_compatibility.mode=path`
- `checkpoint_compatibility.matched_fields`：
  - `scorer_checkpoint.path`
- `checkpoint_compatibility.mismatched_fields`：
  - `flow_checkpoint.path`

原因：

- expected scorer checkpoint 与 actual scorer checkpoint 相同，因此 scorer 仍匹配
- expected flow checkpoint 指向旧 smoke artifact，该 artifact 当前没有内部 metadata
- protocol 因 expected flow checkpoint 缺 metadata，无法进入 `checkpoint_metadata` 模式，只能整体回退到 `path`
- path comparison 随后识别出 flow checkpoint 错配

## 解读

这条结果说明当前 protocol 的边界是清楚的：

- 只有 expected / actual 两侧 checkpoint 都带 metadata，protocol 才能做真正的 metadata-level compatibility
- 只要任一侧缺 metadata，protocol 就必须回退到 `path`

这不是 bug，是当前 compatibility 策略的明确定义。它也说明下一步有两个方向：

- 补齐旧 smoke checkpoint 的 metadata，使真实 file-level metadata mismatch smoke 成立
- 或者保留旧 artifact 不变，继续用单元测试覆盖纯 metadata mismatch 分支

## 下一步

- 增加路径相同但 metadata / fingerprint 被篡改的纯 metadata mismatch case
- 规划是否重训或重写 smoke checkpoint，使所有 protocol artifact 都具备 metadata
- 继续推进真正 seed 维度
