# EXP-0001 Smoke Scaffold

## 日期

2026-04-26

## 目标

验证第一版工程骨架是否能跑通：

`baseline -> blueprint -> solver state -> scorer -> source/frontier pools -> sampler -> verbalizer -> metrics`

## 配置

`configs/smoke.json`

## 运行命令

```bash
PYTHONPATH=src python scripts/run_flow_curriculum.py --config configs/smoke.json
```

## 结果

脚本可正常运行并输出 JSON 指标。

关键输出：

- `rounds`: 3
- `tasks`: 27
- `source_pool`: 10
- `frontier_pool`: 8
- `sampled_blueprints`: 4
- `latent_dim`: 16
- `frontier_alignment`: 1.0
- `accuracy_by_round`: round 1 = 0.556, round 2 = 0.778, round 3 = 1.0

## 结论

第一版 scaffold 可用，并且 baseline 已支持多轮 synthetic 运行。当前结果只证明管线能跑，不证明算法有效。

## 下一步

- buffer 支持更细查询
- schema 文档与代码对齐
- 增加真实 learned scorer 所需的 feature/label 管线
