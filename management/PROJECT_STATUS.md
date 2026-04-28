# 项目状态

最后更新时间：2026-04-28

## 当前总状态

状态：`v2 文档收口中；主系统代码已进入 complete-loop 阶段；全量实验待完成`

## 当前阶段

阶段：`Phase 4-5 之间：完整闭环原型已打通，正在收口文档与实验闭环`

## 近期关键进展

### 已完成

- 完整 tool-use 链路已实现：
  - Tool API 定义
  - API simulator
  - tool call parser
  - tool-aware Generator / Solver / Verifier
- complete FlowCurriculum loop 已打通：
  - warm-up rounds
  - accepted blueprint 历史池
  - source/frontier pool 构造
  - flow-guided blueprint sampling
  - scorer / flow 在线更新
  - GRPO 训练入口
- 大实验入口已统一到 `run_large_scale_experiment.py`
- 文档体系正在从根目录散乱状态迁移回 `docs/` / `management/` / `experiments/` / `sessions/`

### 当前已验证

- `pytest -q` 相关回归通过
- complete loop smoke 在本地 Qwen 服务下可跑通
- `runs/flowcurriculum_complete_test/experiment_results.json` 当前记录：
  - `total_tasks = 100`
  - `accepted_tasks = 68`
  - `acceptance_rate = 0.68`

## 当前仍未完全闭环的点

- solver 训练 checkpoint 尚未真正回注到当前在线 solver
- GRPO 训练对象与在线 solver 仍未完全统一
- repair / dedup 还未在 complete loop 中显式接入
- 论文级全量实验和主消融尚未跑齐

## 当前判断

项目已经不再只是 scaffold。当前状态是：

- 工程主线可运行
- 关键模块可测试
- 结果追踪体系存在

但距离“完全达到 blueprint 的最终论文级效果”还差：

- solver 更新闭环
- canonical verifier / repair / dedup 收口
- full-system / baseline / no-flow 全量证据

## 现在最重要的事

1. 完成文档 canonical 化与根目录清理
2. 继续收口 solver 更新写回闭环
3. 运行并对齐 full-system / baseline / no-flow 全量实验
