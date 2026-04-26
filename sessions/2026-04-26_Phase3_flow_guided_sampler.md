# 2026-04-26 Phase 3 flow-guided sampler scaffold

## 本次目标

把 trained flow checkpoint 接回课程采样主脚本，让 `run_flow_curriculum.py` 可选择 flow-guided sampler。

## 本次实际做了什么

- `configs/smoke_learned.json` 增加 `sampler_type=flow_guided`
- `run_flow_curriculum.py` 支持加载 `LinearVelocityField` checkpoint
- `flow.sampler` 增加 `sample_flow_guided_blueprints`
- `flow.sampler` 增加 `trajectory_diagnostics`
- sampler 使用 `BlueprintEncoder` latent 空间做 velocity guidance 和 frontier matching
- 增加 flow-guided sampler 单元测试
- 增加 EXP-0006 实验报告
- 更新 flow 模块规格和交接文档

## 验证结果

- `pytest -q`：19 passed
- `PYTHONPATH=src python scripts/run_flow_curriculum.py --config configs/smoke_learned.json`：可输出 `sampler_type=flow_guided`
- sampled blueprints：4
- mean guidance shift：约 5.48283
- max guidance shift：约 6.25530

## 当前结果

flow-guided sampler scaffold 可运行。当前实现是一阶段 latent guidance + 最近 frontier blueprint matching，不是完整 blueprint decoder 或多步 flow sampler。

## 下一步

- 增加 velocity norm / smoothness 指标
- 增加 flow train/eval split
- 增加 trajectory JSONL 导出脚本
