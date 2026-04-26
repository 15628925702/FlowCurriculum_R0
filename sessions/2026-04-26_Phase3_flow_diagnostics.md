# 2026-04-26 Phase 3 flow diagnostics scaffold

## 本次目标

补齐 flow train/eval split、velocity norm / smoothness 指标，以及 trajectory JSONL 导出。

## 本次实际做了什么

- 增加 `FlowTrajectoryRecord`
- 增加 `flow.diagnostics`
- 实现 pair-level train/eval split
- 实现 `flow_diagnostics`
- 实现 `build_flow_trajectory_records`
- `train_flow.py` 输出 train/eval/all diagnostics
- 增加 `scripts/export_flow_trajectory.py`
- `configs/flow_train_smoke.json` 增加 trajectory 输出路径和 `eval_pair_fraction`
- 增加 EXP-0007 实验报告
- 更新 flow 模块规格、schema 文档和交接文档

## 验证结果

- `pytest -q`：20 passed
- flow records：9
- train records：6
- eval records：3
- trajectory records：9
- all MSE：约 0.19323
- all mean smoothness：约 1.48800
- eval mean smoothness：约 1.02710

## 当前结果

flow diagnostics scaffold 可运行。当前 trajectory 是 training-record diagnostic，不是正式 rollout trajectory。

## 下一步

- 增加多步 latent integration scaffold
- 增加 flow-guided sampler 与 frontier replay 的同链路对比
- 增加更严格的 flow eval protocol
