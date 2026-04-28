# 当前交接说明

最后更新时间：2026-04-28

## 当前处于什么阶段

项目已经从早期 scaffold 阶段推进到 complete-loop prototype 阶段：

- tool-use 基础设施已接入
- complete FlowCurriculum loop 已打通
- 本地 Qwen smoke 已验证主线可运行
- 文档体系正在从根目录散乱状态迁移到 canonical 结构

## 现在最重要的事情

1. 完成根目录 markdown 清理和索引更新
2. 继续实现 solver 训练结果写回当前在线 solver
3. 跑 full-system / baseline / no-flow 全量实验并更新图表

## 最近已经做了什么

- 建立 `v1` 快照分支（本地）
- 切出 `v2` 继续开发
- 将大实验入口切换到 complete loop
- 修复 tool-use fallback，避免无 API 时输出无效 solver 格式
- 接入 deterministic blueprint encoder
- 让 sampler 使用 reference blueprint 近邻反解码
- 在 complete loop 中加入在线 scorer / flow 更新
- 统一 GRPO 训练入口并优先使用 PyTorch backend
- 在本地 Qwen 服务下验证 complete loop smoke：
  - `100` tasks
  - `68` accepted
  - `acceptance_rate = 0.68`

## 当前不要做什么

- 不要再新增平行主线
- 不要再把根目录当作报告堆放区
- 不要把 smoke 结果当作最终论文结论

## 如果要在新对话里继续

先看这些文件：

- [README.md](/root/flowcurriculum-r0/README.md)
- [management/PROJECT_STATUS.md](/root/flowcurriculum-r0/management/PROJECT_STATUS.md)
- [management/NEXT_ACTIONS.md](/root/flowcurriculum-r0/management/NEXT_ACTIONS.md)
- [management/DECISIONS.md](/root/flowcurriculum-r0/management/DECISIONS.md)
- [experiments/EXPERIMENT_INDEX.md](/root/flowcurriculum-r0/experiments/EXPERIMENT_INDEX.md)
- [docs/IMPLEMENTATION_GAP_ANALYSIS.md](/root/flowcurriculum-r0/docs/IMPLEMENTATION_GAP_ANALYSIS.md)

## 当前上下文一句话

代码主线已经从 scaffold 进入可运行的 complete-loop 原型阶段，但距离 blueprint 的最终完成态仍差 solver 写回闭环和全量实验结果证据。
