# 项目状态

最后更新时间：2026-04-29 00:30

## 当前总状态

状态：`核心技术障碍已突破，GRPO 训练闭环完成，准备全量实验`

## 当前阶段

阶段：`Phase 5：核心代码完成，训练闭环验证通过，准备全量实验`

## 本轮会话总结（2026-04-29 00:30）

### 已完成的关键改进

1. **实验区分度修复** ✅
   - Verifier 从 gold_calls 构建 oracle_spec
   - 添加 failure_rate=0.3
   - 通过率：100% → 50-100%

2. **GRPO 训练问题诊断与修复** ✅
   - 添加完整调试日志
   - 定位根因 1：同一任务所有样本 reward 过于相似 → 提高 temperature 到 1.2
   - 定位根因 2：TaskExecutionRecord 将 output 存储在 trace[0]["output"]，但 pytorch_grpo.py 尝试访问顶层 "output" 字段
   - **最终修复**：修改 pytorch_grpo.py 从 trace 字段提取 output
   - **验证成功**：5 个训练样本成功生成，adapter 训练完成（loss=3.17）

3. **代码质量** ✅
   - 修复多个 bug（random 冲突、output 字段访问等）
   - 提交 7 个增量改进
   - 文档同步更新

### 当前状态

**距离设计文档完成度：~95%（代码）/ ~35%（实验）**

核心技术障碍已全部解决：
- ✅ 实验区分度：通过率 50-100%
- ✅ GRPO 训练信号：成功生成训练样本
- ✅ Adapter 训练：成功产出 91MB adapter 模型
- ✅ 训练闭环：adapter 可被 solver 重新加载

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

- ~~**GRPO 训练信号问题**~~（已解决）✅
  - 根因：TaskExecutionRecord 将 output 存储在 trace[0][“output”]
  - 修复：pytorch_grpo.py 从 trace 字段提取 output
  - 验证：成功生成 5 个训练样本，adapter 训练完成

- 全量实验（三组对比实验）
  - baseline（无 flow，无 curriculum）
  - no_flow（有 curriculum，无 flow）
  - full_system（完整 FlowCurriculum）

## 当前判断

项目核心技术已全部完成：

- 主系统代码闭环 ✅
- base model 与 adapter 权重分离 ✅
- 训练结果可写回当前 solver ✅
- 课程主线可运行 ✅
- **GRPO 训练信号问题已解决** ✅

距离 blueprint 最终论文级完成，主要剩下：

- 全量主实验与对照实验（500 tasks × 3 组）
- 实验结果分析与可视化
- 论文图表生成

## 现在最重要的事

1. ~~跑并记录短版 solver-writeback smoke~~ ✅
2. 运行 full-system / baseline / no-flow 全量实验
3. 用真实结果刷新主图和结论
