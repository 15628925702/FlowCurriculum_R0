# EXP-0008 Sampler Comparison Smoke

## 日期

2026-04-26

## 目标

验证下一组 scaffold 是否跑通：

- flow-guided sampler 支持多步 latent integration
- `run_flow_curriculum.py` 可配置 `flow_integration_steps`
- `compare_samplers.py` 可在同一组 source/frontier pools 上比较 `frontier_replay` 和 `flow_guided`
- 对比报告记录 sampled blueprint、frontier alignment、coverage 和 trajectory 指标

## 配置

`configs/sampler_compare_smoke.json`

关键配置：

- `sample_count`: 4
- `scorer_type`: `learned`
- `flow_checkpoint`: `artifacts/flow/smoke_linear_velocity.json`
- `flow_step_size`: 0.5
- `flow_integration_steps`: 3

## 输入数据 / 样本范围

- baseline smoke：3 轮，每轮 9 个 synthetic task
- source pool：10
- frontier pool：8
- sampler：`frontier_replay` 和 `flow_guided`

## 运行命令

```bash
PYTHONPATH=src python scripts/run_baseline.py --config configs/smoke.json
PYTHONPATH=src python scripts/export_scorer_data.py --config configs/smoke.json
PYTHONPATH=src python scripts/train_scorer.py --config configs/scorer_smoke.json
PYTHONPATH=src python scripts/export_flow_pairs.py --config configs/flow_pair_smoke.json
PYTHONPATH=src python scripts/export_flow_training_data.py --config configs/flow_train_smoke.json
PYTHONPATH=src python scripts/train_flow.py --config configs/flow_train_smoke.json
PYTHONPATH=src python scripts/export_flow_trajectory.py --config configs/flow_train_smoke.json
PYTHONPATH=src python scripts/run_flow_curriculum.py --config configs/smoke_learned.json
PYTHONPATH=src python scripts/compare_samplers.py --config configs/sampler_compare_smoke.json
```

## 结果

`frontier_replay`：

- sampled blueprints：4
- sample domains：`calendar`, `calendar`, `calendar`, `calendar`
- frontier alignment：1.0
- coverage entropy：-0.0
- mean guidance shift：5.48283
- max guidance shift：6.25530

`flow_guided`：

- sampled blueprints：4
- sample domains：`calendar`, `calendar`, `calendar`, `calendar`
- frontier alignment：1.0
- coverage entropy：-0.0
- mean guidance shift：5.48283
- max guidance shift：6.25530

## 指标

本次 comparison report 记录：

- `sample_task_ids`
- `sample_domains`
- `frontier_alignment`
- `coverage_entropy`
- `trajectory.mean_guidance_shift`
- `trajectory.max_guidance_shift`

## 异常与问题

- 当前 smoke 中两个 sampler 选中同类 calendar frontier candidates，指标相同。
- 这只说明同链路对比 scaffold 已跑通，不能说明 flow-guided 优于 frontier replay。
- 当前 learned scorer、latent encoder、linear velocity field 都仍是 smoke scaffold。

## 结论

多步 latent integration 和 sampler comparison scaffold 已跑通。当前 smoke 结果是“可比较但未拉开差异”，下一步应提升 candidate diversity，并补更严格的 flow eval protocol。

## 下一步

- 增加更严格的 flow eval protocol
- 增加更丰富的 frontier pool 和 candidate diversity
- 给 `runs/` 输出增加 run metadata
