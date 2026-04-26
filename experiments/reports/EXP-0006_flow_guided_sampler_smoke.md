# EXP-0006 Flow-Guided Sampler Smoke

## 日期

2026-04-26

## 目标

验证 trained flow checkpoint 能否接回课程采样主链路：

- `run_flow_curriculum.py` 可通过配置选择 `sampler_type=flow_guided`
- sampler 可加载 `LinearVelocityField` checkpoint
- sampler 使用 velocity-guided latent preview 匹配 frontier blueprint
- 输出 trajectory diagnostics

## 配置

`configs/smoke_learned.json`

关键配置：

- `scorer_type`: `learned`
- `sampler_type`: `flow_guided`
- `flow_checkpoint`: `artifacts/flow/smoke_linear_velocity.json`
- `flow_step_size`: `0.5`

## 输入数据 / 样本范围

- baseline smoke：3 轮，每轮 9 个 synthetic task
- scorer feature：27 条
- scorer label：18 条
- latent pairs：3 条
- flow training records：9 条
- flow checkpoint：`artifacts/flow/smoke_linear_velocity.json`

## 运行命令

```bash
PYTHONPATH=src python scripts/run_baseline.py --config configs/smoke.json
PYTHONPATH=src python scripts/export_scorer_data.py --config configs/smoke.json
PYTHONPATH=src python scripts/train_scorer.py --config configs/scorer_smoke.json
PYTHONPATH=src python scripts/export_flow_pairs.py --config configs/flow_pair_smoke.json
PYTHONPATH=src python scripts/export_flow_training_data.py --config configs/flow_train_smoke.json
PYTHONPATH=src python scripts/train_flow.py --config configs/flow_train_smoke.json
PYTHONPATH=src python scripts/run_flow_curriculum.py --config configs/smoke_learned.json
```

## 结果

- `sampler_type`: `flow_guided`
- `scorer_type`: `learned`
- `source_pool`: 10
- `frontier_pool`: 8
- `sampled_blueprints`: 4
- `frontier_alignment`: 1.0
- `coverage_entropy`: -0.0
- `mean_guidance_shift`: 5.48283
- `max_guidance_shift`: 6.25530

## 指标

`trajectory_diagnostics` 当前记录 source blueprint 到 sampled frontier blueprint 的距离：

- `mean_guidance_shift`
- `max_guidance_shift`

该指标只用于确认 trajectory scaffold 有稳定输出，还不能解释为正式 flow 质量。

## 异常与问题

- 当前 sampler 是一步 latent guidance，再回填为最近 frontier blueprint，不直接生成新 blueprint。
- 当前 velocity field 是线性 smoke baseline，不是最终 conditional flow MLP。
- 当前 trajectory diagnostics 还没有 velocity norm / smoothness。

## 结论

flow-guided sampler smoke 已跑通。主脚本现在可以加载 trained flow checkpoint，并通过 `sampler_type=flow_guided` 使用 velocity-guided latent preview 选择 frontier blueprint。

## 下一步

- 增加 velocity norm / smoothness 指标
- 增加 flow train/eval split
- 增加 trajectory 导出脚本，便于检查每一步 latent movement
