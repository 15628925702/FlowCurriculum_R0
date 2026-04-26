# 2026-04-26 Phase 3 Checkpoint Metadata Fingerprint

## 本次目标

把 scorer / flow checkpoint 从“只保存权重与路径级 compatibility”推进到“内部 metadata / fingerprint 可追溯、protocol 可优先校验内部 provenance”。

## 完成内容

- `LinearDifficultyScorer` checkpoint 支持保存 / 加载 `checkpoint_metadata`
- `LinearVelocityField` checkpoint 支持保存 / 加载 `checkpoint_metadata`
- `common.checkpointing` 统一构造 checkpoint provenance：
  - `run_name`
  - `training_config`
  - `training_config_hash`
  - `input_fingerprints`
  - `provenance_hash`
- `train_linear_scorer` 在保存 checkpoint 前写入 scorer metadata
- `train_linear_flow` 在保存 checkpoint 前写入 flow metadata
- `flow.eval_protocol` 的 compatibility 检查优先使用 checkpoint 内部 metadata；若 metadata 缺失，回退到路径级比较
- 修正 protocol 测试，使 path fallback 分支不再依赖仓库中现存 artifact 状态
- 测试扩展到 36 个
- 更新状态、交接、规格与 EXP-0015

## 验证

```bash
pytest -q
git diff --check
PYTHONPATH=src python scripts/train_diverse_pipeline.py --config configs/diverse_training_pipeline.json
PYTHONPATH=src python scripts/eval_flow_protocol.py --config configs/flow_eval_protocol_smoke.json
PYTHONPATH=src python scripts/eval_flow_protocol.py --config configs/flow_eval_protocol_multisplit.json
```

结果：

- `pytest -q`：36 passed
- `git diff --check`：passed
- diverse scorer / flow checkpoint 均写入 `checkpoint_metadata`
- smoke protocol 中 `diverse_retrained`、`diverse_retrained_diverse_flow` 的 compatibility mode 为 `checkpoint_metadata`
- multisplit protocol 中 3 个 scenario 的 compatibility mode 均为 `checkpoint_metadata`

## 注意

当前 metadata-aware compatibility 仍然只是 checkpoint provenance 校验，不代表正式实验协议已经完善。

- 现在还没有专门构造 metadata mismatch / fingerprint mismatch 的 failure scenario
- multisplit 仍是 deterministic sweep，不是真正随机 seed
- diversity guard 仍然只是 sampler-level guard，不是正式方法结论

## 下一步

- 增加 metadata mismatch / fingerprint mismatch 的 protocol failure case
- 扩展真正 seed 维度
- 再推进更原则化的 diversity-aware matching 或 OT pairing
