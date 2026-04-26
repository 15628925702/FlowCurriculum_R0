# Baseline 模块规格

## 模块名

`baseline`

## 目标

提供一个可控、可重复、可记录的 synthetic baseline loop，用于支撑早期 schema、buffer、blueprint、scorer 和 flow 管线开发。

## 当前实现

代码位置：

- `src/flowcurriculum_r0/baseline/loop.py`

当前入口：

- `run_baseline_round(round_id, task_count, generation_config=None)`

## 输入

| 输入 | 类型 | 说明 |
|---|---|---|
| `round_id` | `int` | 当前轮次 |
| `task_count` | `int` | 生成任务数量 |
| `generation_config` | `BaselineGenerationConfig \| dict \| None` | 可选 synthetic task generation 配置 |

## 输出

| 输出 | 类型 | 说明 |
|---|---|---|
| `tasks` | `list[TaskRecord]` | 合成任务 |
| `executions` | `list[TaskExecutionRecord]` | 合成 Solver 执行结果 |

## 当前行为

- 默认领域轮换：`travel`、`finance`、`calendar`
- 部分任务为两步调用，用于测试 call depth
- 成功率随轮次变化，便于测试 Solver state summary
- 可通过配置扩展 domain mix、tool menu、menu size、call depth、constraint density、ambiguity 和 variants

## 当前 generation config 字段

| 字段 | 默认值 | 说明 |
|---|---|---|
| `domains` | `["travel", "finance", "calendar"]` | 合成任务领域轮换 |
| `tool_names` | `["search", "calculate", "lookup"]` | 可用工具池 |
| `menu_size` | `3` | 每个任务暴露的工具菜单大小 |
| `max_call_depth` | `2` | 多步任务最大调用深度 |
| `multi_call_every` | `5` | 每隔多少个任务生成多步调用 |
| `constraint_density` | `0.0` | 追加约束语句的密度 |
| `ambiguity_every` | `0` | 每隔多少个任务追加 ambiguity 触发词，0 表示关闭 |
| `variant_count` | `1` | query variant 数量 |

## 当前限制

- 不是正式 Tool-R0 复现
- 没有真实 LLM Generator / Solver
- 没有真实 verifier

## 下一步

- 支持多轮 orchestrator
- 增加 accepted/rejected/repaired 更真实的记录
- 后续把 synthetic solver 成功率规则也配置化，并补更真实 verifier/repair 行为
