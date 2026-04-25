# EXP-0002 Scorer Data Export

## 日期

2026-04-26

## 目标

验证能否从多轮 baseline buffer 中构造 learned scorer 所需的 feature 和 delayed-gain label。

## 配置

`configs/smoke.json`

## 运行命令

```bash
PYTHONPATH=src python scripts/run_baseline.py --config configs/smoke.json
PYTHONPATH=src python scripts/export_scorer_data.py --config configs/smoke.json
```

## 预期输出

- `runs/smoke/difficulty_features.jsonl`
- `runs/smoke/difficulty_labels.jsonl`
- `runs/smoke/scorer_data_summary.json`

## 当前结论

scorer feature/label 数据管线已具备可运行骨架。当前特征与标签仍是 smoke 级代理，后续需要接入真实 probing、多采样不确定性和更强的语义判断信号。

## 验证结果

- `features`: 27
- `labels`: 18
- 重复运行导出脚本不会重复追加 feature/label

## 已知限制

- 当前 `pass_k` 是单次 success 代理
- 当前 `prediction_entropy` 来自 domain accuracy，不是真实多采样分布
- 当前 label 只用相邻轮次同 domain gain，后续要扩展到更细 bucket
