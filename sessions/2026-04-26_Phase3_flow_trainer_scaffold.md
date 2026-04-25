# 2026-04-26 Phase 3 flow trainer scaffold

## 本次目标

从 latent pairs 构造 flow training records，并训练第一版速度场模型。

## 本次实际做了什么

- 增加 `FlowTrainingRecord`
- 实现 `build_flow_training_records`
- 实现 `LinearVelocityField`
- 实现 `flow_mse`
- 增加 `scripts/export_flow_training_data.py`
- 增加 `scripts/train_flow.py`
- 增加 `configs/flow_train_smoke.json`
- 增加 `EXP-0005_flow_trainer_smoke.md`
- 增加 flow training 测试

## 验证结果

- `pytest -q`：18 passed
- flow training records：9
- flow MSE：约 0.17735
- checkpoint：`artifacts/flow/smoke_linear_velocity.json`

## 当前结果

flow trainer scaffold 可运行。当前 velocity model 是标准库线性 baseline，不是最终 conditional flow MLP。

## 下一步

- 实现 trajectory sampler
- 增加 velocity norm / smoothness 指标
- 让主 curriculum 脚本可选 flow-guided sampler
