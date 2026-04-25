# 项目状态

最后更新时间：2026-04-26

## 当前总状态

状态：`第一版代码骨架已完成，可运行 smoke 测试`

## 当前阶段

阶段：`Phase 1 scorer 数据准备进行中`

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
- 增加 `DifficultyFeatureRecord` 和 `DifficultyLabelRecord`
- 实现 scorer feature builder
- 实现 delayed learning gain label builder
- 实现 `scripts/export_scorer_data.py`
- buffer 支持覆盖写入 difficulty feature/label，避免重复导出污染数据
- 增加 scorer 模块规格和 EXP-0002 实验报告
- 测试扩展到 10 个

## 正在进行

- Phase 1 scorer 数据准备已具备可运行骨架，下一步是 learned scorer 模型与评估接口

## 下一步

1. 实现 learned scorer 的 MLP 模型接口
2. 实现 scorer train/eval 脚本
3. 增加 rank correlation / bucket gain correlation 评估
4. 将 heuristic scorer 和 learned scorer 统一成可替换接口
5. 增加 scorer checkpoint 输出目录

## 当前判断

当前第一版不是正式算法实现，而是“可运行、可测试、可记录”的工程基线。它的价值是让后续 scorer、flow、verbalizer 都有稳定接入点。

- 代码已经能跑通多轮 `baseline -> blueprint -> scorer -> frontier pool -> sampler -> prompt`
- 当前 scorer 和 flow 都是启发式占位，不能当成实验结论
- 下一步重点是把 feature/label 数据实际用于 learned scorer 训练

## 验证结果

- `pytest -q`：10 passed
- `PYTHONPATH=src python scripts/run_flow_curriculum.py --config configs/smoke.json`：可正常输出 smoke 指标
- `PYTHONPATH=src python scripts/run_baseline.py --config configs/smoke.json`：可正常输出多轮 baseline summary
- `PYTHONPATH=src python scripts/export_scorer_data.py --config configs/smoke.json`：可输出 27 条 feature 和 18 条 label

## 进入下一阶段的条件

满足以下条件后，进入 Phase 3 flow：

- learned scorer 可训练
- scorer eval 指标可输出
- learned scorer 在 smoke 数据上能完成 train/eval 闭环
- flow 可以读取 learned scorer 分数作为 pool 构造依据
