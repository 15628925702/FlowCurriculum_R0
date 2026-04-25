# 项目状态

最后更新时间：2026-04-26

## 当前总状态

状态：`第一版代码骨架已完成，可运行 smoke 测试`

## 当前阶段

阶段：`Phase 0 基础工程完成，准备进入 Phase 1 baseline 与 buffer 深化`

## 已完成

- 新建项目工作区 `/root/flowcurriculum-r0`
- 建立基础目录结构
- 建立项目总控文档体系
- 建立模板、交接、实验、决策、风险、待办文档
- 明确当前主线范围与不做事项
- 初始化 git 仓库，主分支为 `main`
- 建立 Python 包骨架与 `pyproject.toml`
- 建立第一版核心 schema：任务、执行、蓝图、Solver 状态、课程批次
- 实现 JSONL task buffer
- 实现 baseline smoke loop
- 实现 blueprint 抽取器和 deterministic encoder
- 实现启发式 difficulty scorer
- 实现 source/frontier pool 构造与简化 frontier sampler
- 实现 summary prompt verbalizer
- 增加 smoke 配置、运行脚本和 4 个单元测试

## 正在进行

- 准备从 scaffold 进入更完整的 Phase 1

## 下一步

1. 扩展 baseline loop，使其能支持多轮运行和更真实的 accepted/rejected 记录
2. 完善 `TaskBlueprint` 字段定义和 `specs/DATA_SCHEMAS.md`
3. 增加实验运行目录输出，不只写 buffer
4. 建立第一份实验报告：`EXP-0001_smoke_scaffold`
5. 开始拆 `Phase 1` 的任务清单

## 当前判断

当前第一版不是正式算法实现，而是“可运行、可测试、可记录”的工程基线。它的价值是让后续 scorer、flow、verbalizer 都有稳定接入点。

- 代码已经能跑通 `baseline -> blueprint -> scorer -> frontier pool -> sampler -> prompt`
- 当前 scorer 和 flow 都是启发式占位，不能当成实验结论
- 下一步重点是把 baseline 和数据记录做厚，而不是直接上复杂模型

## 验证结果

- `pytest -q`：4 passed
- `PYTHONPATH=src python scripts/run_flow_curriculum.py --config configs/smoke.json`：可正常输出 smoke 指标

## 进入下一阶段的条件

满足以下条件后，进入 Phase 2 scorer：

- baseline 支持多轮任务生成与记录
- blueprint schema 补全并写入规范
- task buffer 可稳定按 round/domain/error type 查询
- 至少有一份正式 smoke 实验报告
