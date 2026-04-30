# 当前交接说明

最后更新时间：2026-04-29 20:00

## 当前处于什么阶段

三组 500-task 实验已跑完，但发现两个核心 bug 导致结果无效。Bug 已修复，quick smoke 已验证，等待重跑。

## 已发现并修复的 Bug（本轮关键）

### Bug 1：pool 只用 accepted 任务
- **位置**：`src/flowcurriculum_r0/baseline/flowcurriculum_complete.py`
- **问题**：`accepted_entries` 只收录 reward=1.0 的任务，导致 source/frontier pool 里全是成功任务，pass@k 全为 1.0，scorer 无法区分难度
- **修复**：引入 `all_entries`（含所有任务），用 `1 - pass@k` 作为真实难度信号传给 `build_pools`

### Bug 2：scorer ranking loss 卡在 0.1
- **位置**：`_prepare_flow_context` 函数（同文件）
- **问题**：`relu(0.1 - (score_fr - score_src))` 永远触发，因为 source/frontier 都是成功任务，分数相近
- **修复**：scorer 改用 MSE 对 pass@k 监督训练，flow 训练单独进行，不再混合 ranking loss

### Bug 3：500-task 配置参数错误（已修复）
- `solver_sample_temperature`：0.3 → 1.2
- `failure_rate`：0.0 → 0.3
- `solver_samples_per_task`：2 → 3

## 无效的实验结果（不可用）

以下结果因 bug 产生，不可用于论文：
- `runs/baseline_500`：67.8%
- `runs/no_flow_500`：69.0%
- `runs/full_system_500`：64.6%（full_system 反而最差，是 bug 导致的）

## 已验证的修复

`quick_full_system`（3轮×10任务）验证通过：
- scorer_loss：0.096 → 0.208（在学习，不再卡在 0.1）
- flow_pairs：3 → 6（正常增长）
- source_pool / frontier_pool 有真实分布

## 现在最重要的事情

1. 跑 mini_v2 验证（5轮×20任务，约 30-40 分钟）确认趋势正确
2. mini 通过后跑全量 500-task 实验
3. 分析结果，生成论文图表

## 关键文件

- 主循环：`src/flowcurriculum_r0/baseline/flowcurriculum_complete.py`
- 配置（已修复）：`configs/baseline_500.json`, `configs/no_flow_500.json`, `configs/full_system_500.json`
- Mini 配置：`configs/baseline_mini_v2.json`, `configs/no_flow_mini_v2.json`, `configs/full_system_mini_v2.json`
- Quick 配置：`configs/quick_baseline.json`, `configs/quick_full_system.json`
- 运行脚本：`scripts/run_flowcurriculum_complete.py`
- 全量脚本：`run_all_experiments.sh`

## 如果要在新对话里继续

先看这些文件（按优先级）：

1. `sessions/HANDOFF.md`（本文件）
2. `management/NEXT_ACTIONS.md`
3. `management/PROJECT_STATUS.md`
4. `src/flowcurriculum_r0/baseline/flowcurriculum_complete.py`（主循环，已修复）

## 当前上下文一句话

核心 bug（pool 只用 accepted 任务 + scorer ranking loss 卡死）已修复并 smoke 验证，下一步是跑 mini_v2 确认趋势，然后重跑全量实验。
