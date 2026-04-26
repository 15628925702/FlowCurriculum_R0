# 当前交接说明

最后更新时间：2026-04-26

## 当前处于什么阶段

项目已经完成第一版代码骨架、scorer 训练/评估闭环、flow pair scaffold、flow trainer scaffold、flow-guided sampler scaffold、flow diagnostics scaffold、sampler comparison scaffold，以及 run metadata scaffold。当前下一步是更严格的 flow eval protocol 和 frontier diversity。

## 现在最重要的事情

1. 增加更严格的 flow eval protocol
2. 增加更丰富的 frontier pool 和 candidate diversity
3. 给 baseline 领域/工具菜单做配置化
4. 增加 sampler comparison 差异解释字段

## 最近已经做了什么

- 建立项目根目录
- 建立文档、管理、实验、交接、模板结构
- 写好项目总控文档
- 明确项目主题和边界
- 初始化 git 仓库并切到 `main`
- 建立 Python 包骨架
- 实现核心 schema、JSONL buffer、baseline loop、blueprint extractor、heuristic scorer、frontier sampler、summary prompt verbalizer
- 添加 `configs/smoke.json`
- 添加 `scripts/run_baseline.py` 和 `scripts/run_flow_curriculum.py`
- 添加 4 个单元测试并通过
- baseline 支持 3 轮 synthetic 运行
- buffer 支持 round/domain/source/success/error_type 查询
- buffer 支持 accepted/rejected 和 summary
- `specs/DATA_SCHEMAS.md` 已更新
- 增加 baseline/blueprint 模块规格
- 测试扩展到 7 个并通过
- 增加 `DifficultyFeatureRecord` / `DifficultyLabelRecord`
- 实现 scorer feature/label builder
- 增加 `scripts/export_scorer_data.py`
- 增加 scorer 模块规格和 EXP-0002
- 测试扩展到 10 个并通过
- 实现 `LinearDifficultyScorer`
- 实现 `train_scorer.py` / `eval_scorer.py`
- 增加 `ScorerService`，支持 heuristic/learned 切换
- `run_flow_curriculum.py` 可加载 learned scorer
- 增加 EXP-0003
- 测试扩展到 13 个并通过
- 增加 scorer round-based train/eval split
- 增加 bucket gain correlation
- 测试扩展到 14 个并通过
- 增加 `LatentPairRecord`
- 实现 nearest pairing
- 增加 `export_flow_pairs.py`
- 增加 `flow_pair_smoke.json`
- 增加 flow 模块规格和 EXP-0004
- 测试扩展到 16 个并通过
- 增加 `FlowTrainingRecord`
- 实现 flow training sample builder
- 实现 `LinearVelocityField`
- 增加 `export_flow_training_data.py`
- 增加 `train_flow.py`
- 增加 EXP-0005
- 测试扩展到 18 个并通过
- `run_flow_curriculum.py` 支持 `sampler_type=flow_guided`
- `flow_guided` sampler 可加载 `LinearVelocityField` checkpoint
- sampler 用 trained latent velocity 做一步 guidance，再匹配最近 frontier blueprint
- curriculum summary 输出 `sampler_type`、`scorer_type` 和 `trajectory`
- `configs/smoke_learned.json` 接入 `flow_checkpoint` 和 `flow_step_size`
- 增加 EXP-0006
- 测试扩展到 19 个并通过
- 增加 `FlowTrajectoryRecord`
- 增加 flow pair-level train/eval split
- 增加 velocity norm / smoothness diagnostics
- `train_flow.py` 输出 train/eval/all diagnostics
- 增加 `export_flow_trajectory.py`
- 增加 EXP-0007
- 测试扩展到 20 个并通过
- flow-guided sampler 支持多步 latent integration
- `run_flow_curriculum.py` 支持 `flow_integration_steps`
- 增加 `compare_samplers.py`
- 增加 `sampler_compare_smoke.json`
- 增加 EXP-0008
- 测试扩展到 21 个并通过
- 增加 `common.run_metadata`
- 关键 summary JSON 输出 config、git commit、dirty 状态和 command metadata
- 增加 EXP-0009
- 增加 `docs/IMPLEMENTATION_GAP_ANALYSIS.md`
- 测试扩展到 22 个并通过

## 接下来最推荐的动作

- 增加更严格的 flow eval protocol，同时增加 frontier candidate diversity。当前对照设计文档工程完成度约 35%，论文级方案约 25%；下一步要让 comparison 能产生可解释差异。

## 当前不要做什么

- 不要直接开始写复杂 verbalizer
- 不要直接开始做大实验
- 不要把当前 heuristic scorer 和 sampler 当成正式算法结论

## 如果要在新对话里继续

先把以下文件给新对话看：

- `README.md`
- `management/PROJECT_STATUS.md`
- `management/NEXT_ACTIONS.md`
- `management/DECISIONS.md`
- `sessions/HANDOFF.md`

## 当前上下文一句话

项目已完成 `Phase 0`、Phase 1 scorer 链路和 Phase 3 可追溯 smoke scaffold，下一步是 flow eval protocol / frontier diversity。
