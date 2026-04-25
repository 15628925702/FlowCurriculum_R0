# 项目章程

## 项目名

FlowCurriculum-R0

## 项目目标

在保留 `Tool-R0` 基本框架的基础上，研究并实现一种新的课程生成机制，使系统不再主要依赖：

- 多次 `Solver probing`
- 手工 band-pass difficulty reward

而是依赖：

- richer difficulty feedback
- task blueprint 表示
- frontier-conditioned flow matching

来生成更高价值、更连续、更可解释的任务课程。

## 本项目当前范围

### 当前要做

- 可控版 baseline
- task blueprint 抽取与表示
- richer difficulty scorer
- blueprint latent flow
- flow-guided curriculum 闭环
- 实验与机制分析

### 当前不做

- token-level flow 直接生成文本
- full end-to-end joint training
- teacher-oracle bridge
- 多环境大规模扩展
- 大而全系统平台化

## 成功标准

至少在以下某几项上有清晰收益：

- frontier alignment
- learning gain efficiency
- saturation delay
- training stability
- 最终 benchmark 表现

## 失败信号

若长期出现下面情况，需要及时收缩范围：

- blueprint 表示效果始终很差
- scorer 对 delayed gain 没有可用相关性
- flow 学不到稳定方向
- 课程指标提升但端到端闭环完全跑不稳

## 工作原则

- 先低风险主线，后高上限扩展
- 先证明课程机制有价值，再追最终分数
- 所有关键结论必须落文档，不依赖记忆
