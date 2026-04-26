# EXP-0007 Flow Diagnostics Smoke

## 日期

2026-04-26

## 目标

验证 flow diagnostics scaffold 是否能完成：

- flow training records 按 pair 做 train/eval split
- `train_flow.py` 输出 train/eval/all 指标
- 指标包含 velocity norm 和 smoothness
- `export_flow_trajectory.py` 导出可检查的 trajectory JSONL

## 配置

`configs/flow_train_smoke.json`

关键配置：

- `steps_per_pair`: 3
- `eval_pair_fraction`: 0.34
- `trajectory_path`: `runs/smoke/flow_trajectory.jsonl`
- `trajectory_summary_path`: `runs/smoke/flow_trajectory_summary.json`

## 输入数据 / 样本范围

- latent pairs：3 条
- flow training records：9 条
- train records：6 条
- eval records：3 条

## 运行命令

```bash
PYTHONPATH=src python scripts/run_baseline.py --config configs/smoke.json
PYTHONPATH=src python scripts/export_scorer_data.py --config configs/smoke.json
PYTHONPATH=src python scripts/train_scorer.py --config configs/scorer_smoke.json
PYTHONPATH=src python scripts/export_flow_pairs.py --config configs/flow_pair_smoke.json
PYTHONPATH=src python scripts/export_flow_training_data.py --config configs/flow_train_smoke.json
PYTHONPATH=src python scripts/train_flow.py --config configs/flow_train_smoke.json
PYTHONPATH=src python scripts/export_flow_trajectory.py --config configs/flow_train_smoke.json
```

## 结果

- `records`: 9
- `train_records`: 6
- `eval_records`: 3
- `trajectory_records`: 9
- `trajectory_path`: `runs/smoke/flow_trajectory.jsonl`

## 指标

`train_flow.py` 和 `export_flow_trajectory.py` 输出：

- `mse`
- `mean_velocity_norm`
- `max_velocity_norm`
- `mean_target_velocity_norm`
- `mean_velocity_error_norm`
- `mean_smoothness`
- `max_smoothness`

本次 smoke 结果：

- all MSE：0.19323
- eval MSE：0.13536
- all mean velocity norm：3.19642
- all mean smoothness：1.48800
- eval mean smoothness：1.02710

## 异常与问题

- 当前 split 是 deterministic pair-level split，只用于 smoke 验证。
- 当前 smoothness 是相邻 `u` 的预测速度变化 norm，不代表正式连续流质量。
- 当前 trajectory 是 training-record diagnostic，不是 rollout 采样轨迹。

## 结论

flow diagnostics smoke 已跑通。现在 flow trainer 有 train/eval/all 诊断输出，trajectory 可导出为 JSONL，后续可以基于这些记录检查 velocity field 是否平滑、是否过拟合 train pairs。

## 下一步

- 增加更严格的 flow eval protocol
- 增加多步 latent integration scaffold
- 增加 flow-guided sampler 与 frontier replay 的对比报告
