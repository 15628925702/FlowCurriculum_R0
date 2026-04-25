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
- train split: 9 feature/label pairs
- eval split: 9 feature/label pairs
- train `mse`: 0.000041
- train `rank_correlation`: 0.843
- eval `mse`: 0.0767
- eval `rank_correlation`: 0.281
- eval `bucket_gain_correlation`: 0.281

## 结论

learned scorer 的第一版可运行。当前模型是标准库实现的线性 scorer，用于建立训练、评估、checkpoint 和服务加载接口。评估已从训练集自评改为 round-based train/eval split，因此当前 eval 指标更保守。它不是最终模型。

## 下一步

- 让 flow pool builder 可显式记录使用的 scorer 类型
- 定义 `LatentPairRecord`
- 开始 source/frontier pairing scaffold
