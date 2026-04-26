# 数据结构规范

最后更新时间：2026-04-26

当前版本：`schema-v0.1`

这份文档必须和 `src/flowcurriculum_r0/schemas/` 保持一致。新增字段时，先改 schema，再改这里。

说明：scorer / flow checkpoint 内部的 `checkpoint_metadata` 属于 artifact-level provenance schema，不属于 `src/flowcurriculum_r0/schemas/` 下的 JSONL record schema，因此在本文件中只做说明，不单独建 dataclass。

---

## 1. TaskRecord

代码位置：`src/flowcurriculum_r0/schemas/task.py`

用途：表示一条完整工具调用任务。

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `task_id` | `str` | 是 | 全局唯一任务 ID |
| `round_id` | `int` | 是 | 任务生成轮次 |
| `query` | `str` | 是 | 用户问题 |
| `tool_menu` | `list[ToolSpec]` | 是 | 可用工具菜单 |
| `gold_calls` | `list[ToolCall]` | 是 | 目标工具调用序列 |
| `spec` | `TaskSpec` | 是 | 任务规格 |
| `source` | `str` | 否 | 任务来源，默认 `baseline` |

## 2. ToolSpec

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `name` | `str` | 是 | 工具名 |
| `description` | `str` | 是 | 工具描述 |
| `parameters` | `dict[str, str]` | 否 | 参数名与类型说明 |

## 3. ToolCall

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `name` | `str` | 是 | 被调用工具名 |
| `arguments` | `dict[str, Any]` | 否 | 工具参数 |

## 4. TaskSpec

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `domain` | `str` | 是 | 任务领域 |
| `context_type` | `str` | 否 | 上下文类型，默认 `synthetic` |
| `source` | `str` | 否 | 规格来源 |
| `metadata` | `dict[str, Any]` | 否 | 扩展信息 |

当前 synthetic baseline 会在 `metadata.generation` 中记录部分生成配置快照，例如 `menu_size`、`max_call_depth` 和 `constraint_density`；这些字段只作为配置追溯信息，不改变 `TaskSpec` schema。

## 5. TaskExecutionRecord

代码位置：`src/flowcurriculum_r0/schemas/execution.py`

用途：记录 Solver 对任务的一次执行结果。

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `task_id` | `str` | 是 | 对应任务 ID |
| `round_id` | `int` | 是 | 执行轮次 |
| `solver_id` | `str` | 是 | Solver 标识 |
| `success` | `bool` | 是 | 是否成功 |
| `reward` | `float` | 是 | 奖励值 |
| `error_type` | `ErrorType` | 否 | 错误类型 |
| `steps` | `int` | 否 | 执行步数 |
| `trace` | `list[dict]` | 否 | 执行轨迹 |

## 6. ErrorType

| 值 | 说明 |
|---|---|
| `none` | 无错误 |
| `format` | 格式错误 |
| `structural` | 调用结构错误 |
| `semantic` | 语义错误 |
| `grounding` | 参数或证据 grounding 错误 |
| `invalid` | 无效任务或无效执行 |

## 7. TaskBlueprint

代码位置：`src/flowcurriculum_r0/schemas/blueprint.py`

用途：任务的结构画像，后续 scorer 和 flow 都围绕它工作。

| 字段 | 类型 | 说明 |
|---|---|---|
| `task_id` | `str` | 来源任务 ID |
| `round_id` | `int` | 来源轮次 |
| `domain` | `str` | 领域 |
| `context_type` | `str` | 上下文类型 |
| `menu_size` | `int` | 工具菜单大小 |
| `gold_call_count` | `int` | 目标调用数量 |
| `call_depth` | `int` | 调用深度，当前等于 `gold_call_count` |
| `dependency_density` | `float` | 多步依赖密度的启发式估计 |
| `cross_tool_coupling` | `float` | 跨工具耦合程度 |
| `parameter_graph_width` | `int` | 单次调用最大参数数 |
| `query_length` | `int` | query token 数 |
| `constraint_count` | `int` | 约束词数量 |
| `lexical_specificity` | `float` | 词汇具体性 |
| `ambiguity_indicator` | `float` | 歧义指标 |
| `grounding_score` | `float` | gold call 是否能在工具菜单中 grounding |
| `parser_robustness` | `float` | 是否容易结构化解析 |
| `semantic_fragility` | `float` | 语义脆弱性 |
| `repairability` | `float` | 可修复性 |

## 8. SolverStateSummary

代码位置：`src/flowcurriculum_r0/schemas/state.py`

用途：描述当前 Solver 的状态，供 scorer 和 flow 使用。

| 字段 | 类型 | 说明 |
|---|---|---|
| `round_id` | `int` | 当前轮次 |
| `overall_accuracy` | `float` | 总体准确率 |
| `bucket_accuracy` | `dict[str, float]` | 按领域或 bucket 的准确率 |
| `error_histogram` | `dict[str, int]` | 错误类型分布 |
| `coverage_gaps` | `dict[str, float]` | 覆盖缺口 |
| `tool_depth_weakness` | `dict[str, float]` | 按调用深度的弱点 |
| `loss_trend` | `list[float]` | 预留训练 loss 趋势 |

## 9. CurriculumBatchRecord

代码位置：`src/flowcurriculum_r0/schemas/curriculum.py`

用途：记录一轮实际用于训练的课程任务集合。

| 字段 | 类型 | 说明 |
|---|---|---|
| `round_id` | `int` | 课程轮次 |
| `task_ids` | `list[str]` | 课程包含的任务 ID |
| `source_stats` | `dict[str, Any]` | source pool 统计 |
| `frontier_stats` | `dict[str, Any]` | frontier pool 统计 |

## 10. DifficultyFeatureRecord

代码位置：`src/flowcurriculum_r0/schemas/scorer.py`

用途：learned scorer 的输入样本。当前由 `scorer/feature_builder.py` 从 `TaskBlueprint`、执行结果和 Solver 状态生成。

| 字段 | 类型 | 说明 |
|---|---|---|
| `task_id` | `str` | 对应任务 ID |
| `round_id` | `int` | 来源轮次 |
| `domain` | `str` | 任务领域 |
| `pass_k` | `float` | 当前 smoke 版本中等价于单次 success |
| `prediction_entropy` | `float` | 基于 domain accuracy 的不确定性代理 |
| `self_consistency` | `float` | 一致性代理，当前为 `1 - entropy` |
| `semantic_judge_score` | `float` | 语义质量代理 |
| `error_type` | `str` | 执行错误类型 |
| `novelty_score` | `float` | 领域覆盖缺口代理 |
| `repairability` | `float` | blueprint 可修复性 |
| `risk_score` | `float` | 任务风险代理 |
| `query_length` | `int` | query 长度 |
| `call_depth` | `int` | 调用深度 |
| `dependency_density` | `float` | 依赖密度 |
| `solver_domain_accuracy` | `float` | 当前领域准确率 |
| `solver_overall_accuracy` | `float` | 当前总体准确率 |

## 11. DifficultyLabelRecord

代码位置：`src/flowcurriculum_r0/schemas/scorer.py`

用途：learned scorer 的训练标签。当前由相邻轮次的 delayed learning gain 构造。

| 字段 | 类型 | 说明 |
|---|---|---|
| `task_id` | `str` | 对应当前轮任务 ID |
| `round_id` | `int` | 当前轮次 |
| `domain` | `str` | 任务领域 |
| `delayed_gain` | `float` | 综合延迟收益 |
| `bucket_gain` | `float` | 下一轮同领域准确率提升 |
| `invalid_delta` | `float` | 无效错误率下降量 |
| `semantic_fix_delta` | `float` | semantic/grounding 错误率下降量 |

## 12. LatentPairRecord

代码位置：`src/flowcurriculum_r0/schemas/flow.py`

用途：flow matching 训练前的数据对象，表示一个 source blueprint latent 到 frontier blueprint latent 的配对。

| 字段 | 类型 | 说明 |
|---|---|---|
| `pair_id` | `str` | 配对 ID |
| `round_id` | `int` | 来源轮次 |
| `source_task_id` | `str` | source 任务 ID |
| `frontier_task_id` | `str` | frontier 任务 ID |
| `source_score` | `float` | source 任务 scorer 分数 |
| `frontier_score` | `float` | frontier 任务 scorer 分数 |
| `cost` | `float` | latent 空间距离 |
| `pairing_type` | `str` | 当前支持 `nearest` |
| `z0` | `list[float]` | source latent |
| `z1` | `list[float]` | frontier latent |

## 13. FlowTrainingRecord

代码位置：`src/flowcurriculum_r0/schemas/flow.py`

用途：flow matching 训练样本，由 `LatentPairRecord` 插值得到。

| 字段 | 类型 | 说明 |
|---|---|---|
| `sample_id` | `str` | 样本 ID |
| `pair_id` | `str` | 来源 pair ID |
| `round_id` | `int` | 来源轮次 |
| `u` | `float` | flow time，位于 0 到 1 之间 |
| `z_u` | `list[float]` | 插值后的 latent |
| `target_velocity` | `list[float]` | 目标速度，当前为 `z1 - z0` |

## 14. FlowTrajectoryRecord

代码位置：`src/flowcurriculum_r0/schemas/flow.py`

用途：记录 flow velocity field 在 training records 上的预测速度和 trajectory 诊断。

| 字段 | 类型 | 说明 |
|---|---|---|
| `trajectory_id` | `str` | trajectory 记录 ID |
| `sample_id` | `str` | 对应 flow training sample ID |
| `pair_id` | `str` | 来源 pair ID |
| `round_id` | `int` | 来源轮次 |
| `split` | `str` | `train`、`eval` 或 `all` |
| `u` | `float` | flow time |
| `z_u` | `list[float]` | 插值后的 latent |
| `predicted_velocity` | `list[float]` | velocity field 预测速度 |
| `target_velocity` | `list[float]` | 目标速度 |
| `velocity_norm` | `float` | 预测速度 L2 norm |
| `target_velocity_norm` | `float` | 目标速度 L2 norm |
| `velocity_error_norm` | `float` | 预测速度误差 L2 norm |
| `next_velocity_delta_norm` | `float` | 同 pair 下一 time step 的预测速度变化 norm |

## 15. 当前未实现但计划中的对象

| 对象 | 计划用途 |
|---|---|
| blueprint decoder record | 后续记录 latent 到 blueprint 的生成/约束修复结果 |

这些对象等 flow sampler/trajectory analysis 继续推进时再正式落代码。
