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
- `scripts/compare_samplers.py`
- `scripts/eval_flow_protocol.py`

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
| checkpoint | JSON | 第一版线性速度场和 checkpoint metadata |
| flow-guided samples | `list[TaskBlueprint]` | 由速度场 latent guidance 匹配出的 frontier blueprints |
| trajectory diagnostics | `dict[str, float]` | 当前包含 guidance shift 统计 |

## 当前 pairing 策略

当前实现支持三种 pairing 策略：

### `nearest_pairing`（默认）

- 对每个 source latent `z0`
- 在 frontier pool 中找欧氏距离最近的 `z1`
- 输出一条 `LatentPairRecord`

### `diversity_aware_pairing`

- 对每个 source latent `z0`
- 在 frontier pool 中找 adjusted cost 最小的 `z1`
- adjusted cost = euclidean distance + diversity penalty
- diversity penalty 基于已匹配的 domain / call_depth / menu_size / constraint_count 计数
- penalty 权重：domain=1.0, depth=0.5, menu=0.3, constraint=0.2
- 可通过 `diversity_weight` 参数控制整体 penalty 强度

### `ot_pairing`

- 使用 scipy `linear_sum_assignment` 求解全局最优配对
- 构造 cost matrix：`cost[i][j] = euclidean_distance(source[i], frontier[j])`
- 支持 unbalanced case（padding 虚拟节点）
- 输出全局最优 `LatentPairRecord` 列表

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
- 保存的 flow checkpoint 当前还会写入 `checkpoint_metadata`，包含 `run_name`、`training_config`、`training_config_hash`、训练输入 fingerprint 和 `provenance_hash`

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
- `sampler_type=flow_guided`：加载 `flow_checkpoint`，对 source blueprint latent 做 velocity guidance，再匹配最近的 frontier blueprint

当前 flow-guided sampler 不直接解码生成新 blueprint，而是：

1. 用 `BlueprintEncoder(latent_dim=velocity_field.output_dim)` 编码 source blueprint
2. 构造 preview `FlowTrainingRecord`
3. 调用 `LinearVelocityField.predict`
4. 按 `flow_step_size` 和 `flow_integration_steps` 做多步 latent movement
5. 在 frontier pool 中选取与 guided latent 最近的 blueprint

`integrate_flow_guided_latent` 可直接返回多步 latent path，当前用于 smoke 检查，不做 blueprint decode。

### Matching 策略

当前 flow-guided sampler 支持两种 matching 策略：

- `matching_strategy="nearest"`（默认）：选择欧氏距离最近的 frontier blueprint
- `matching_strategy="diversity_aware"`：选择 adjusted cost 最小的 frontier blueprint，adjusted cost 包含 diversity penalty（基于已匹配的 domain / call_depth / menu_size / constraint_count）

## 当前 sampler comparison scaffold

`compare_samplers.py` 在同一组 baseline/scorer/source/frontier pools 上比较：

- `frontier_replay`
- `flow_guided`

输出到 `runs/<run_name>/sampler_comparison_summary.json`，记录：

- sampled blueprint 数量
- sampled task IDs
- sampled domains
- sampled call depths
- sampled menu sizes
- domain / call depth / menu size distributions
- frontier alignment
- coverage entropy
- trajectory guidance shift
- source/frontier pool diversity
- sampler 差异解释字段

`frontier_replay` 当前支持可选 `frontier_replay_diversify_by="domain"`，用于在 richer smoke 配置中按 domain 做 deterministic round-robin replay。默认不启用，保持原 smoke 行为。

`flow_guided` 当前支持可选 `flow_guided_diversify_by="domain"`，用于在 nearest frontier matching 时优先选择尚未覆盖的 frontier domain。默认不启用，保持原 flow-guided 行为。该选项是 sampler-level diversity guard，不是正式 decoder 或 OT pairing。

`comparison_explanation` 当前包含：

- `sample_id_overlap`
- `sample_id_jaccard`
- `frontier_alignment_delta`
- `coverage_entropy_delta`
- `mean_guidance_shift_delta`
- `domain_distribution_delta`
- `call_depth_distribution_delta`
- `menu_size_distribution_delta`
- `primary_difference`

## 当前 flow eval protocol scaffold

`eval_flow_protocol.py` 读取 protocol config，按多个 scenario 重复运行 sampler comparison，并输出：

- scenario-level sampler comparison summary
- aggregate frontier alignment delta
- aggregate coverage entropy delta
- aggregate mean guidance shift delta
- frontier pool entropy min/max
- primary difference counts
- scenario flags
- scenario criteria result
- protocol-level `passed`
- protocol-level `violations`

Protocol scenario 支持 `sweeps`，用于把同一个 base scenario 展开为多个 deterministic split-like variants。当前 sweep 可覆盖：

- `round_id`
- `rounds`
- `sample_count`
- `buffer_dir`
- `summary_path`
- 其他 sampler/scorer/flow config overrides

当前 flags 包含：

- `low_diversity_scenarios`
- `flow_entropy_drop_scenarios`
- `same_bucket_scenarios`

当前 scenario criteria 支持：

- `min_frontier_pool_entropy`
- `min_coverage_entropy_delta`
- `min_frontier_alignment_delta`
- `max_mean_guidance_shift_delta`
- `require_primary_difference_not_same_bucket`
- `require_checkpoint_compatibility`

Scenario 可选 `expected_checkpoints`：

- `scorer_checkpoint`
- `flow_checkpoint`

当配置 `require_checkpoint_compatibility=true` 时，protocol 会优先比较 scenario checkpoint 内部 `checkpoint_metadata` 与 `expected_checkpoints` 对应 checkpoint 的内部 metadata；如果任一侧缺 metadata，再回退到路径级比较。当前 metadata 对比字段包括：

- `artifact_family`
- `run_name`
- `training_config_hash`
- `provenance_hash`
- `input_fingerprints`

第一版配置为 `configs/flow_eval_protocol_smoke.json`，包含：

- `base_smoke`
- `diverse_smoke`
- `diverse_retrained`
- `diverse_retrained_diverse_flow`

多 split smoke 配置为 `configs/flow_eval_protocol_multisplit.json`，当前包含：

- `guarded_diverse_round1_n8`
- `guarded_diverse_round2_n8`
- `guarded_diverse_round1_n12`

当前主脚本输出：

- `sampler_type`
- `scorer_type`
- `flow_integration_steps`
- `trajectory.mean_guidance_shift`
- `trajectory.max_guidance_shift`

## 当前限制

- 当前支持 nearest / diversity_aware / OT pairing，但在当前 smoke 规模下 OT 与 diversity_aware greedy 效果相近
- 还不是真正 conditional flow MLP
- 还不是多步 ODE/SDE trajectory sampler
- flow split 当前是 deterministic pair-level split，不是正式实验协议
- flow eval protocol 当前仍是 smoke protocol，只聚合固定 scenarios，不是正式 benchmark
- flow-guided sampler 当前只做 frontier candidate matching，不做 blueprint decoder
- 当前 smoke 对比可能与 frontier replay 选中同一类 frontier candidates，不能解读为 flow 优势
- richer smoke 已能构造跨 domain / call depth 的 pools，但当前 learned scorer 和 linear velocity 仍可能偏向同一类 candidate，不能解读为正式算法结论
- `flow_guided_diversify_by` 是防止 domain collapse 的诊断性 guard，不能替代正式 diversity-aware flow 或 decoder
- 当前 latent encoder 是 deterministic scaffold
- 当前 learned scorer 仍是 smoke 级线性基线
- diversity-aware matching 是关键瓶颈，pairing 策略影响相对较小

## 下一步

- 验证 OT 和 extended diversity dimensions 在更大规模下的优势
- 增加更严格的 flow eval protocol
- 增加更丰富的 frontier pool 和 candidate diversity
- 把 smoke protocol 扩展成多 split / 多 seed / richer checkpoint protocol
- 增加 diversity_weight 的自适应调整
- 后续可替换为 PyTorch MLP velocity field
