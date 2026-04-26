# EXP-0016 Checkpoint Guardrail Failure

## 日期

2026-04-26

## 目标

验证 flow eval protocol 不只是“能通过正确配置”，还能够在 checkpoint 预期与实际不一致时稳定失败，并输出可解释的 mismatch 诊断。

## 配置

`configs/flow_eval_protocol_checkpoint_guardrail.json`

关键设置：

- scenario 实际使用：
  - `artifacts/scorer/diverse_linear_scorer.json`
  - `artifacts/flow/diverse_linear_velocity.json`
- `expected_checkpoints` 故意指向：
  - `artifacts/scorer/smoke_linear_scorer.json`
  - `artifacts/flow/smoke_linear_velocity.json`
- criteria：
  - `require_checkpoint_compatibility=true`
  - `require_checkpoint_metadata_mode=true`

## 运行命令

```bash
PYTHONPATH=src python scripts/eval_flow_protocol.py --config configs/flow_eval_protocol_checkpoint_guardrail.json
```

## 结果

protocol 顶层：

- `passed`: `false`
- `violations`: 2 条

scenario：

- `diverse_retrained_expected_smoke_checkpoint`
- `checkpoint_compatibility.compatible=false`
- `checkpoint_compatibility.mode=path`
- `checkpoint_compatibility.mismatched_fields`：
  - `scorer_checkpoint.path`
  - `flow_checkpoint.path`

criteria failure：

- `require_checkpoint_compatibility`
- `require_checkpoint_metadata_mode`

原因：

- expected checkpoint 指向 smoke artifact，而实际 scenario 用的是 diverse retrained artifact
- 由于 smoke checkpoint 没有内部 metadata，protocol 无法进入 `checkpoint_metadata` 模式，只能回退到 `path`
- 路径又与 expected checkpoint 不一致，因此 protocol 预期失败

## 解读

这条 negative smoke 很重要：它证明当前 protocol 不是“只会在正确配置下打勾”，而是已经具备 guardrail 行为，能拦住错误 checkpoint 组合，并区分：

- `checkpoint_compatibility` 本身失败
- 无法满足 `require_checkpoint_metadata_mode`

这仍然只是工程 guardrail，不是正式实验协议。后续还需要：

- metadata mismatch / fingerprint mismatch 但路径不同或相同的更细 failure case
- 真正 seed 维度
- 更原则化的 matching objective

## 下一步

- 增加 metadata mismatch / fingerprint mismatch 的更细 failure case
- 扩展真正 seed 维度
- 再推进 diversity-aware matching 或 OT pairing
