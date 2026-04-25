# EXP-0004 Flow Pair Export

## 日期

2026-04-26

## 目标

验证能否从已有 baseline buffer 和 learned scorer checkpoint 构建：

- source pool
- frontier pool
- latent pair records

## 配置

`configs/flow_pair_smoke.json`

## 运行命令

```bash
PYTHONPATH=src python scripts/run_baseline.py --config configs/smoke.json
PYTHONPATH=src python scripts/export_scorer_data.py --config configs/smoke.json
PYTHONPATH=src python scripts/train_scorer.py --config configs/scorer_smoke.json
PYTHONPATH=src python scripts/export_flow_pairs.py --config configs/flow_pair_smoke.json
```

## 预期输出

- `runs/smoke/latent_pairs.jsonl`
- `runs/smoke/flow_pair_summary.json`

## 当前结论

flow pair 数据准备已具备 scaffold。当前 pairing 是 nearest pairing，不是 OT pairing；当前 latent encoder 也是 deterministic scaffold。

## 验证结果

- `blueprints`: 9
- `source_pool`: 3
- `frontier_pool`: 2
- `pairs`: 3
- `mean_cost`: 4.208
- `max_cost`: 6.263
- scorer: learned linear scorer
