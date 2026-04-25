# 项目状态

最后更新时间：2026-04-26

## 当前总状态

状态：`第一版代码骨架已完成，可运行 smoke 测试`

## 当前阶段

阶段：`Phase 3 flow trainer scaffold 完成`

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
- 实现 `LinearDifficultyScorer`
- 实现 feature vectorizer、标准化、JSON checkpoint
- 实现 scorer eval：MSE 和 rank correlation
- 增加 `scripts/train_scorer.py` 和 `scripts/eval_scorer.py`
- 增加 `ScorerService`，支持 heuristic/learned scorer 切换
- `run_flow_curriculum.py` 可通过配置加载 learned scorer
- 增加 `configs/scorer_smoke.json` 和 `configs/smoke_learned.json`
- 增加 EXP-0003 实验报告
- 测试扩展到 13 个
- scorer 训练增加 round-based train/eval split
- scorer 评估增加 `bucket_gain_correlation`
- `eval_scorer.py` 同时输出 all/train/eval 指标
- 测试扩展到 14 个
- 增加 `LatentPairRecord`
- 实现 nearest source/frontier latent pairing
- buffer 支持 latent pairs 覆盖写入和读取
- 增加 `scripts/export_flow_pairs.py`
- 增加 `configs/flow_pair_smoke.json`
- 增加 flow 模块规格和 EXP-0004 实验报告
- 测试扩展到 16 个
- 增加 `FlowTrainingRecord`
- 从 latent pairs 构造 flow training records
- 实现 `LinearVelocityField`
- 增加 `scripts/export_flow_training_data.py`
- 增加 `scripts/train_flow.py`
- 增加 `configs/flow_train_smoke.json`
- 增加 EXP-0005 实验报告
- 测试扩展到 18 个

## 正在进行

- flow trainer scaffold 已可交接，下一步是 flow eval split 与 trajectory diagnostics

## 下一步

1. 增加 flow train/eval split
2. 增加 velocity norm / smoothness 指标
3. 增加 trajectory sampling scaffold
4. 让 flow sampler 使用 trained velocity checkpoint 做一步或多步积分
5. 再考虑 PyTorch MLP velocity field

## 当前判断

当前第一版不是正式算法实现，而是“可运行、可测试、可记录”的工程基线。它的价值是让后续 scorer、flow、verbalizer 都有稳定接入点。

- 代码已经能跑通多轮 `baseline -> blueprint -> scorer -> frontier pool -> sampler -> prompt`
- 当前 scorer 和 flow 都是启发式占位，不能当成实验结论
- flow trainer 已能从 latent pairs 训练线性速度场，下一步重点是让它能产生可诊断 trajectory

## 验证结果

- `pytest -q`：18 passed
- `PYTHONPATH=src python scripts/run_flow_curriculum.py --config configs/smoke.json`：可正常输出 smoke 指标
- `PYTHONPATH=src python scripts/run_baseline.py --config configs/smoke.json`：可正常输出多轮 baseline summary
- `PYTHONPATH=src python scripts/export_scorer_data.py --config configs/smoke.json`：可输出 27 条 feature 和 18 条 label
- `PYTHONPATH=src python scripts/train_scorer.py --config configs/scorer_smoke.json`：可输出 checkpoint
- `PYTHONPATH=src python scripts/eval_scorer.py --config configs/scorer_smoke.json`：eval MSE 约 0.0767，eval rank correlation 约 0.281
- `PYTHONPATH=src python scripts/export_flow_pairs.py --config configs/flow_pair_smoke.json`：输出 3 条 latent pair
- `PYTHONPATH=src python scripts/export_flow_training_data.py --config configs/flow_train_smoke.json`：输出 9 条 flow training record
- `PYTHONPATH=src python scripts/train_flow.py --config configs/flow_train_smoke.json`：flow MSE 约 0.17735

## 进入下一阶段的条件

满足以下条件后，进入 flow-guided sampler：

- flow velocity checkpoint 可加载
- trajectory sampling 可运行
- trajectory 指标可输出
- `run_flow_curriculum.py` 可选择 sampler 类型
