# 项目状态

最后更新时间：2026-04-28 22:45

## 当前总状态

状态：`小规模实验已有区分度，正在验证三组对比实验的有效性`

## 当前阶段

阶段：`Phase 4-5 收口：核心代码完成，小规模实验调优中，准备全量实验`

## 近期关键进展（本轮会话）

### 刚刚完成

- **实验区分度问题修复**：
  - Verifier 现在能从 gold_calls 构建 oracle_spec 进行严格验证
  - 提高 solver_sample_temperature 到 0.7，增加样本多样性
  - 增加 solver_samples_per_task 到 3
  - 添加 failure_rate=0.3 模拟真实难度
  - **结果**：baseline 小实验从 100% 降到 75% 通过率，有区分度了

- **三组对比实验配置就绪**：
  - baseline_smoke_v2.json: 无 flow，纯 GRPO
  - no_flow_smoke_v2.json: 有 richer scorer，无 flow
  - full_system_smoke.json: 完整 FlowCurriculum（flow + scorer + GRPO）

### 之前已完成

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

- **GRPO 训练信号问题**（已定位根因）：
  - ✅ 已确认：all_execution_records 包含所有样本（12个）
  - ✅ 已确认：样本正确分组到各任务
  - ❌ **根本问题**：同一任务的所有样本 reward 过于相似（都成功或都失败）
  - 原因：solver temperature=0.7 仍不够高，或 verifier 太宽松
  - **解决方案**：需要提高 solver temperature 到 1.0+ 或让 verifier 更严格，使同一任务的样本产生成功/失败混合

- 全量实验等 GRPO 训练信号修复后进行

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
