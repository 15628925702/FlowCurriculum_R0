# 项目总览

## 项目一句话

FlowCurriculum-R0 要做的是：把零数据自演化工具 Agent 的课程生成，从高成本、低解释性的启发式筛选，升级成基于 richer difficulty feedback 和 flow matching 的连续课程分布建模。

## 主线目标

在保留 Tool-R0 风格 `Generator -> Solver -> Verifier` 框架前提下，新增：

- richer difficulty feedback scorer
- task blueprint encoder
- frontier-conditioned flow model

并验证：

- 课程是否更贴近 competence frontier
- 课程信号效率是否提升
- 训练是否更稳定、饱和是否更慢

## 当前实现范围

当前仓库已经包含：

- tool-use baseline scaffolding
- blueprint extraction and encoding
- scorer / flow / sampler modules
- complete loop prototype
- experiment and report tracking system

## 当前边界

第一阶段仍然不做：

- token-level flow 直接生成文本
- full end-to-end joint training
- teacher-oracle bridge
- 多环境大规模平台化扩展

## 推荐阅读顺序

1. [README.md](/root/flowcurriculum-r0/README.md)
2. [management/PROJECT_CHARTER.md](/root/flowcurriculum-r0/management/PROJECT_CHARTER.md)
3. [management/PROJECT_STATUS.md](/root/flowcurriculum-r0/management/PROJECT_STATUS.md)
4. [docs/ROADMAP.md](/root/flowcurriculum-r0/docs/ROADMAP.md)
5. [specs/ARCHITECTURE.md](/root/flowcurriculum-r0/specs/ARCHITECTURE.md)
6. [experiments/EXPERIMENT_INDEX.md](/root/flowcurriculum-r0/experiments/EXPERIMENT_INDEX.md)
