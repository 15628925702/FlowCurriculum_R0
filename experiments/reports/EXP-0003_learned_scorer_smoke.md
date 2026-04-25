# EXP-0003 Learned Scorer Smoke

## 日期

2026-04-26

## 目标

验证 learned scorer 是否能完成：

- 从 feature/label JSONL 训练
- 输出 checkpoint
- 评估 MSE 和 rank correlation
- 被 flow curriculum 脚本以 `scorer_type=learned` 加载

## 配置

- `configs/smoke.json`
- `configs/scorer_smoke.json`
- `configs/smoke_learned.json`

## 运行命令

```bash
PYTHONPATH=src python scripts/run_baseline.py --config configs/smoke.json
PYTHONPATH=src python scripts/export_scorer_data.py --config configs/smoke.json
PYTHONPATH=src python scripts/train_scorer.py --config configs/scorer_smoke.json
PYTHONPATH=src python scripts/eval_scorer.py --config configs/scorer_smoke.json
PYTHONPATH=src python scripts/run_flow_curriculum.py --config configs/smoke_learned.json
```

## 结果

- `features`: 27
- `labels`: 18
- checkpoint: `artifacts/scorer/smoke_linear_scorer.json`
- `mse`: 0.00737
- `rank_correlation`: 0.92

## 结论

learned scorer 的第一版可运行。当前模型是标准库实现的线性 scorer，用于建立训练、评估、checkpoint 和服务加载接口。它不是最终模型。

## 下一步

- 增加 train/eval split
- 增加 bucket gain correlation
- 让 flow pool builder 可显式记录使用的 scorer 类型
