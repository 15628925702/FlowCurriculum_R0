# 2026-04-26 Phase 3 sampler comparison scaffold

## 本次目标

增加多步 latent integration，并让 flow-guided sampler 与 frontier replay 能在同一链路下对比。

## 本次实际做了什么

- `sample_flow_guided_blueprints` 支持 `integration_steps`
- 增加 `integrate_flow_guided_latent`
- `run_flow_curriculum.py` 支持 `flow_integration_steps`
- `configs/smoke_learned.json` 使用 3 步 integration
- 增加 `configs/sampler_compare_smoke.json`
- 增加 `scripts/compare_samplers.py`
- 增加 EXP-0008 实验报告
- 更新 flow 模块规格、项目状态和交接文档

## 验证结果

- `pytest -q`：21 passed
- `run_flow_curriculum.py --config configs/smoke_learned.json`：可输出 `flow_integration_steps=3`
- `compare_samplers.py --config configs/sampler_compare_smoke.json`：可输出 replay/flow-guided 同链路对比

## 当前结果

sampler comparison scaffold 可运行。本次 smoke 中两个 sampler 都选中 calendar frontier candidates，frontier alignment 都为 1.0，coverage entropy 都为 -0.0；这说明比较链路跑通，但不能说明 flow-guided 优于 replay。

## 下一步

- 增加更严格的 flow eval protocol
- 增加更丰富的 frontier pool 和 candidate diversity
- 给 `runs/` 输出增加 run metadata
