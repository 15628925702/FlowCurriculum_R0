# 项目状态

最后更新时间：2026-04-28

## 当前总状态

状态：`complete-loop 主线已具备 Qwen base + adapter 写回路径；全量实验待运行`

## 当前阶段

阶段：`Phase 4-5 收口：代码闭环基本完成，剩余主要是稳定验证与全量实验`

## 近期关键进展

### 已完成

- tool-use 基础设施已实现：
  - Tool API 定义
  - API simulator
  - tool call parser
  - tool-aware Generator / Solver / Verifier
- complete FlowCurriculum loop 已接通：
  - warm-up rounds
  - accepted blueprint 历史池
  - source/frontier pool 构造
  - flow-guided blueprint sampling
  - scorer / flow 在线更新
  - GRPO 训练入口
  - repair / dedup
- generator / solver 后端已同步：
  - generator 使用 `hf_local_base`
  - solver 使用 `hf_local_adapter`
- Qwen base + adapter 写回路径已实现：
  - adapter 单独训练
  - adapter 单独保存
  - solver 支持 `reload_adapter(...)`

### 当前已验证

- `pytest -q` 相关回归通过
- adapter 训练 smoke 可产出独立 adapter 目录
- solver adapter reload 已单独验证成功
- complete loop smoke 曾在本地 Qwen 服务下跑通：
  - `runs/flowcurriculum_complete_test/experiment_results.json`
  - `total_tasks = 100`
  - `accepted_tasks = 68`
  - `acceptance_rate = 0.68`

## 当前仍未完全闭环的点

- 训练后 adapter 写回对下一轮 solver 行为变化的稳定证据还需补一次短 smoke
- GRPO 仍是简化版实现，尚未扩到更完整的论文级策略优化设计
- full-system / baseline / no-flow 全量实验尚未跑齐
- 图表和最终论文结论还未用最新真实实验结果刷新

## 当前判断

项目已经不再是 scaffold，也不再只是“模块齐了但主线未接”。当前状态是：

- 主系统代码闭环基本完成
- base model 与 adapter 权重分离
- 训练结果可写回当前 solver
- 课程主线可运行

距离 blueprint 最终论文级完成，主要剩下：

- solver 写回闭环的稳定行为验证
- 更完整的 GRPO / verifier 证据
- 全量主实验与对照实验

## 现在最重要的事

1. 跑并记录短版 solver-writeback smoke
2. 运行 full-system / baseline / no-flow 全量实验
3. 用真实结果刷新主图和结论
