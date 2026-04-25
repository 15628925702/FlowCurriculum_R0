# 项目状态

最后更新时间：2026-04-26

## 当前总状态

状态：`第一版代码骨架已完成，可运行 smoke 测试`

## 当前阶段

阶段：`Phase 1 baseline 与 buffer 深化进行中`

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
- baseline smoke loop 支持 3 轮合成运行
- buffer 支持按 round/domain/source/success/error_type 查询
- buffer 支持 accepted/rejected 任务切片和 summary
- `runs/smoke/` 支持输出 baseline 与 flow curriculum summary
- `specs/DATA_SCHEMAS.md` 已和当前 schema 对齐
- 增加 baseline 和 blueprint 模块规格
- 测试扩展到 7 个

## 正在进行

- Phase 1 仍在推进，下一步是 learned scorer 所需的数据准备

## 下一步

1. 定义 `DifficultyFeatureRecord` 和 `DifficultyLabelRecord`
2. 实现 scorer feature builder
3. 实现 delayed learning gain label builder
4. 将 smoke baseline 输出转为 scorer 可训练样本
5. 补 `specs/modules/scorer.md`

## 当前判断

当前第一版不是正式算法实现，而是“可运行、可测试、可记录”的工程基线。它的价值是让后续 scorer、flow、verbalizer 都有稳定接入点。

- 代码已经能跑通多轮 `baseline -> blueprint -> scorer -> frontier pool -> sampler -> prompt`
- 当前 scorer 和 flow 都是启发式占位，不能当成实验结论
- 下一步重点是把 scorer 的 feature/label 数据管线做出来

## 验证结果

- `pytest -q`：7 passed
- `PYTHONPATH=src python scripts/run_flow_curriculum.py --config configs/smoke.json`：可正常输出 smoke 指标
- `PYTHONPATH=src python scripts/run_baseline.py --config configs/smoke.json`：可正常输出多轮 baseline summary

## 进入下一阶段的条件

满足以下条件后，进入正式 learned scorer 训练：

- `DifficultyFeatureRecord` / `DifficultyLabelRecord` schema 落地
- feature builder 和 label builder 有测试
- smoke 数据能导出 scorer train/eval 表
- heuristic scorer 和 learned scorer 有统一接口
