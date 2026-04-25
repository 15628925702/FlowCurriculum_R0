# Baseline 模块规格

## 模块名

`baseline`

## 目标

提供一个可控、可重复、可记录的 synthetic baseline loop，用于支撑早期 schema、buffer、blueprint、scorer 和 flow 管线开发。

## 当前实现

代码位置：

- `src/flowcurriculum_r0/baseline/loop.py`

当前入口：

- `run_baseline_round(round_id, task_count)`

## 输入

| 输入 | 类型 | 说明 |
|---|---|---|
| `round_id` | `int` | 当前轮次 |
| `task_count` | `int` | 生成任务数量 |

## 输出

| 输出 | 类型 | 说明 |
|---|---|---|
| `tasks` | `list[TaskRecord]` | 合成任务 |
| `executions` | `list[TaskExecutionRecord]` | 合成 Solver 执行结果 |

## 当前行为

- 领域轮换：`travel`、`finance`、`calendar`
- 部分任务为两步调用，用于测试 call depth
- 成功率随轮次变化，便于测试 Solver state summary

## 当前限制

- 不是正式 Tool-R0 复现
- 没有真实 LLM Generator / Solver
- 没有真实 verifier

## 下一步

- 支持多轮 orchestrator
- 增加 accepted/rejected/repaired 更真实的记录
- 增加可配置领域和工具菜单
