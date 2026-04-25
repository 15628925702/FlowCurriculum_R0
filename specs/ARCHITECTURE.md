# 系统架构说明

## 目标架构

主系统由以下部分组成：

- Generator
- Solver
- Verifier / Repair / Dedup
- Task Buffer
- Task Blueprint Extractor
- Solver State Summary
- Difficulty Scorer
- Blueprint Encoder
- Frontier-Conditioned Flow
- Verbalizer

## 低风险主线数据流

`历史任务 -> blueprint -> scorer -> source/frontier pools -> flow -> blueprint prior -> verbalizer -> 新任务 -> verifier -> curriculum set -> solver`

## 第一版设计原则

- 模块职责分清
- 不做端到端反传
- Generator 先冻结
- Flow 只负责课程分布，不直接负责文本生成
