# 项目状态

最后更新时间：2026-04-26

## 当前总状态

状态：`第一版 run metadata smoke 已跑通`

## 当前阶段

阶段：`Phase 3 可追溯 smoke scaffold 完成`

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
- `run_flow_curriculum.py` 支持 `sampler_type=frontier_replay|flow_guided`
- `flow_guided` sampler 可加载 `LinearVelocityField` checkpoint
- flow sampler 使用 trained latent velocity 做一步 guidance，再匹配最近 frontier blueprint
- curriculum summary 输出 `sampler_type`、`scorer_type` 和 trajectory diagnostics
- `configs/smoke_learned.json` 接入 `flow_checkpoint` 和 `flow_step_size`
- 增加 EXP-0006 实验报告
- 测试扩展到 19 个
- 增加 `FlowTrajectoryRecord`
- 增加 `flow.diagnostics`：pair-level train/eval split、velocity norm、smoothness
- `train_flow.py` 输出 train/eval/all flow diagnostics
- 增加 `scripts/export_flow_trajectory.py`
- `configs/flow_train_smoke.json` 增加 trajectory 输出路径和 `eval_pair_fraction`
- 增加 EXP-0007 实验报告
- 测试扩展到 20 个
- flow-guided sampler 支持多步 latent integration
- `run_flow_curriculum.py` 支持 `flow_integration_steps`
- 增加 `configs/sampler_compare_smoke.json`
- 增加 `scripts/compare_samplers.py`
- sampler comparison report 可同链路比较 `frontier_replay` 和 `flow_guided`
- 增加 EXP-0008 实验报告
- 测试扩展到 21 个
- 增加 `common.run_metadata`
- 关键 run summary 输出 config、git commit、dirty 状态和 command metadata
- 增加 EXP-0009 实验报告
- 增加 `docs/IMPLEMENTATION_GAP_ANALYSIS.md`
- 测试扩展到 22 个

## 正在进行

- run metadata scaffold 已可交接，下一步是更严格的 flow eval protocol 和 candidate diversity

## 下一步

1. 增加更严格的 flow eval protocol
2. 增加更丰富的 frontier pool 和 candidate diversity
3. 给 baseline 领域/工具菜单做配置化
4. 增加 sampler comparison 差异解释字段
5. 再考虑 PyTorch MLP velocity field

## 当前判断

当前第一版不是正式算法实现，而是“可运行、可测试、可记录”的工程基线。它的价值是让后续 scorer、flow、verbalizer 都有稳定接入点。

- 代码已经能跑通多轮 `baseline -> blueprint -> scorer -> frontier pool -> sampler -> prompt`
- 当前 scorer 和 flow 都是启发式占位，不能当成实验结论
- flow trainer 已能从 latent pairs 训练线性速度场，主 curriculum 脚本已能加载 checkpoint 做多步 flow-guided frontier matching，flow diagnostics 已能输出 split metrics 和 trajectory JSONL，sampler comparison 已能同链路对比 replay 与 flow-guided
- 对照 `/root/方案2/设计文档/FlowCurriculum_R0_Blueprint.pdf`，当前工程执行计划完成度约 35%，论文级方案完成度约 25%，详见 `docs/IMPLEMENTATION_GAP_ANALYSIS.md`

## 验证结果

- `pytest -q`：22 passed
- `PYTHONPATH=src python scripts/run_flow_curriculum.py --config configs/smoke.json`：可正常输出 smoke 指标
- `PYTHONPATH=src python scripts/run_baseline.py --config configs/smoke.json`：可正常输出多轮 baseline summary
- `PYTHONPATH=src python scripts/export_scorer_data.py --config configs/smoke.json`：可输出 27 条 feature 和 18 条 label
- `PYTHONPATH=src python scripts/train_scorer.py --config configs/scorer_smoke.json`：可输出 checkpoint
- `PYTHONPATH=src python scripts/eval_scorer.py --config configs/scorer_smoke.json`：eval MSE 约 0.0767，eval rank correlation 约 0.281
- `PYTHONPATH=src python scripts/export_flow_pairs.py --config configs/flow_pair_smoke.json`：输出 3 条 latent pair
- `PYTHONPATH=src python scripts/export_flow_training_data.py --config configs/flow_train_smoke.json`：输出 9 条 flow training record
- `PYTHONPATH=src python scripts/train_flow.py --config configs/flow_train_smoke.json`：输出 train/eval/all diagnostics，all MSE 约 0.19323
- `PYTHONPATH=src python scripts/export_flow_trajectory.py --config configs/flow_train_smoke.json`：输出 9 条 trajectory record，all mean smoothness 约 1.48800
- `PYTHONPATH=src python scripts/run_flow_curriculum.py --config configs/smoke_learned.json`：可输出 `sampler_type=flow_guided`，`flow_integration_steps=3`，sampled blueprints 4 条，mean guidance shift 约 5.48283
- `PYTHONPATH=src python scripts/compare_samplers.py --config configs/sampler_compare_smoke.json`：可输出 replay/flow-guided 同链路 comparison，当前 smoke 下两者 frontier alignment 都为 1.0，coverage entropy 都为 -0.0
- 关键 summary JSON 已包含 `metadata.config`、`metadata.git.commit`、`metadata.git.dirty` 和 `metadata.command`

## 进入下一阶段的条件

以下 flow-guided sampler 条件已满足：

- flow velocity checkpoint 可加载
- trajectory sampling 可运行
- trajectory 指标可输出
- `run_flow_curriculum.py` 可选择 sampler 类型

以下 flow diagnostics 条件已满足：

- velocity norm / smoothness 可输出
- flow train/eval split 可运行
- trajectory 可导出并检查 latent movement

以下 sampler 对比/多步 integration 条件已满足：

- 多步 latent trajectory 可运行
- flow-guided sampler 与 frontier replay 可同配置对比

以下 run metadata 条件已满足：

- runs 输出包含 config snapshot
- runs 输出包含 git commit 和 dirty 状态
- runs 输出包含 command metadata

进入下一步 flow eval protocol 的条件：

- eval protocol 不再只依赖 smoke split
- frontier pool 有足够 candidate diversity
- comparison report 能解释 replay 与 flow-guided 的差异来源
