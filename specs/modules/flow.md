# Flow 模块规格

## 模块名

`flow`

## 目标

把历史任务蓝图分成 source/frontier pools，构造 flow matching 训练数据，并用训练好的速度场 checkpoint 辅助课程采样。

## 当前实现

代码位置：

- `src/flowcurriculum_r0/flow/pool_builder.py`
- `src/flowcurriculum_r0/flow/pairing.py`
- `src/flowcurriculum_r0/flow/training_data.py`
- `src/flowcurriculum_r0/flow/linear_velocity.py`
- `src/flowcurriculum_r0/flow/diagnostics.py`
- `src/flowcurriculum_r0/flow/sampler.py`
- `src/flowcurriculum_r0/schemas/flow.py`

脚本：

- `scripts/export_flow_pairs.py`
- `scripts/export_flow_training_data.py`
- `scripts/train_flow.py`
- `scripts/export_flow_trajectory.py`
- `scripts/run_flow_curriculum.py`

## 输入

| 输入 | 类型 | 说明 |
|---|---|---|
| `TaskBlueprint` | dataclass | 任务蓝图 |
| scorer score | float | learning value 分数 |
| `BlueprintEncoder` | object | 把 blueprint 编码成 latent |

## 输出

| 输出 | 类型 | 说明 |
|---|---|---|
| source pool | `list[(TaskBlueprint, score)]` | 低分或安全任务池 |
| frontier pool | `list[(TaskBlueprint, score)]` | 高分边界任务池 |
| `LatentPairRecord` | dataclass | source latent 到 frontier latent 的配对 |
| `FlowTrainingRecord` | dataclass | flow matching 训练样本 |
| `FlowTrajectoryRecord` | dataclass | 速度场预测与 trajectory 诊断记录 |
| checkpoint | JSON | 第一版线性速度场 |
| flow-guided samples | `list[TaskBlueprint]` | 由速度场 latent guidance 匹配出的 frontier blueprints |
| trajectory diagnostics | `dict[str, float]` | 当前包含 guidance shift 统计 |

## 当前 pairing 策略

当前实现为 `nearest_pairing`：

- 对每个 source latent `z0`
- 在 frontier pool 中找欧氏距离最近的 `z1`
- 输出一条 `LatentPairRecord`

## 当前 flow training scaffold

当前第一版不是神经网络 flow，而是标准库实现的线性速度场：

```text
target_velocity = W [z_u, u] + b
```

用于验证：

- latent pair 能否转成 training records
- flow trainer 是否能保存 checkpoint
- flow loss 是否能被稳定记录

`train_flow.py` 当前支持按 pair 做 train/eval split：

- `eval_pair_fraction` 控制 eval pair 比例
- 训练只使用 train records
- summary 同时输出 `train_metrics`、`eval_metrics`、`all_metrics`
- 指标包含 MSE、velocity norm、target velocity norm、velocity error norm、smoothness

## 当前 flow diagnostics scaffold

`export_flow_trajectory.py` 读取 flow training records 和 checkpoint，输出：

- `runs/<run_name>/flow_trajectory.jsonl`
- `runs/<run_name>/flow_trajectory_summary.json`

每条 `FlowTrajectoryRecord` 包含：

- split：`train` 或 `eval`
- `z_u`
- `predicted_velocity`
- `target_velocity`
- `velocity_norm`
- `target_velocity_norm`
- `velocity_error_norm`
- `next_velocity_delta_norm`

## 当前 flow-guided sampler scaffold

`run_flow_curriculum.py` 支持两种 sampler：

- 默认 `sampler_type=frontier_replay`：直接循环采样 frontier pool
- `sampler_type=flow_guided`：加载 `flow_checkpoint`，对 source blueprint latent 做一步 velocity guidance，再匹配最近的 frontier blueprint

当前 flow-guided sampler 不直接解码生成新 blueprint，而是：

1. 用 `BlueprintEncoder(latent_dim=velocity_field.output_dim)` 编码 source blueprint
2. 构造 preview `FlowTrainingRecord`
3. 调用 `LinearVelocityField.predict`
4. 按 `flow_step_size` 做一步 latent movement
5. 在 frontier pool 中选取与 guided latent 最近的 blueprint

当前主脚本输出：

- `sampler_type`
- `scorer_type`
- `trajectory.mean_guidance_shift`
- `trajectory.max_guidance_shift`

## 当前限制

- 还不是 OT pairing
- 还不是真正 conditional flow MLP
- 还不是多步 ODE/SDE trajectory sampler
- flow split 当前是 deterministic pair-level split，不是正式实验协议
- flow-guided sampler 当前只做 frontier candidate matching，不做 blueprint decoder
- 当前 latent encoder 是 deterministic scaffold
- 当前 learned scorer 仍是 smoke 级线性基线

## 下一步

- 增加更严格的 flow eval protocol
- 增加多步 latent integration scaffold
- 增加 flow-guided sampler 与 frontier replay 的对比报告
- 后续可替换为 PyTorch MLP velocity field
