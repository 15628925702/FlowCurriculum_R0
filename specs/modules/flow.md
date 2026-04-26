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
- `src/flowcurriculum_r0/flow/sampler.py`
- `src/flowcurriculum_r0/schemas/flow.py`

脚本：

- `scripts/export_flow_pairs.py`
- `scripts/export_flow_training_data.py`
- `scripts/train_flow.py`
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
- flow-guided sampler 当前只做 frontier candidate matching，不做 blueprint decoder
- 当前 latent encoder 是 deterministic scaffold
- 当前 learned scorer 仍是 smoke 级线性基线

## 下一步

- 增加 train/eval split
- 增加 smoothness / velocity norm 指标
- 增加 trajectory 导出脚本
- 后续可替换为 PyTorch MLP velocity field
