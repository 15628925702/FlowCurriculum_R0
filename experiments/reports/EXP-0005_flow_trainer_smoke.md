# EXP-0005 Flow Trainer Smoke

## 日期

2026-04-26

## 目标

验证 flow trainer scaffold 是否能完成：

- 从 latent pairs 构造 flow training records
- 训练第一版 velocity field
- 输出 flow checkpoint
- 输出 flow loss

## 配置

`configs/flow_train_smoke.json`

## 运行命令

```bash
PYTHONPATH=src python scripts/run_baseline.py --config configs/smoke.json
PYTHONPATH=src python scripts/export_scorer_data.py --config configs/smoke.json
PYTHONPATH=src python scripts/train_scorer.py --config configs/scorer_smoke.json
PYTHONPATH=src python scripts/export_flow_pairs.py --config configs/flow_pair_smoke.json
PYTHONPATH=src python scripts/export_flow_training_data.py --config configs/flow_train_smoke.json
PYTHONPATH=src python scripts/train_flow.py --config configs/flow_train_smoke.json
```

## 结果

- `pairs`: 3
- `records`: 9
- `steps_per_pair`: 3
- `input_dim`: 17
- `output_dim`: 16
- flow MSE: 0.17735
- checkpoint: `artifacts/flow/smoke_linear_velocity.json`

## 结论

flow trainer scaffold 已经跑通。当前模型是线性速度场，只用于验证训练接口、checkpoint 和 loss 记录，不代表最终 flow matching 模型。

## 下一步

- 增加 flow train/eval split
- 增加 trajectory sampling
- 增加 smoothness / velocity norm 指标
