# 当前交接说明

最后更新时间：2026-04-26

## 当前处于什么阶段

项目已经完成第一版代码骨架、scorer 训练/评估闭环、flow pair scaffold、flow trainer scaffold、flow-guided sampler scaffold、flow diagnostics scaffold、sampler comparison scaffold、run metadata scaffold、candidate diversity scaffold、flow eval protocol scaffold、diversity-aware sampler scaffold、thresholded eval protocol scaffold、multisplit eval protocol scaffold、checkpoint metadata-aware eval protocol scaffold，以及 metadata field mismatch protocol；下一步是真正 seed 维度和更原则化 matching。

## 现在最重要的事情

1. 增加真正 seed 维度，而不只是 deterministic config sweep
2. 设计更原则化的 diversity-aware matching 或 OT pairing
3. 进一步配置化 synthetic solver 成功率和 error distribution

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
- baseline synthetic task generation 支持配置化 domain mix、tool menu、menu size、call depth、constraint density、ambiguity 和 variants
- 增加 `configs/sampler_compare_diverse.json`
- frontier replay 支持可选 domain round-robin diversity
- sampler comparison summary 增加 pool diversity、domain/depth/menu distribution 和 difference explanation
- 增加 EXP-0010
- sampler comparison 核心逻辑下沉为 `flow.comparison`
- 增加 `flow.eval_protocol`
- 增加 `scripts/eval_flow_protocol.py`
- 增加 `configs/flow_eval_protocol_smoke.json`
- flow eval protocol 可聚合 base/diverse scenarios，并输出 aggregate 与 scenario flags
- 增加 EXP-0011
- scorer / flow 数据导出和训练逻辑下沉为可复用模块
- 增加 `scripts/train_diverse_pipeline.py`
- 增加 `configs/diverse_training_pipeline.json`
- diverse scorer / flow checkpoint 可训练
- flow-guided sampler 支持可选 `flow_guided_diversify_by="domain"`
- flow eval protocol 增加 `diverse_retrained` 和 `diverse_retrained_diverse_flow`
- `diverse_retrained_diverse_flow` 将 coverage entropy delta 从约 -1.082 提升到 0.0
- 增加 EXP-0012
- flow eval protocol 支持 scenario-level criteria、protocol-level `passed` 和 `violations`
- `configs/flow_eval_protocol_smoke.json` 已配置 smoke thresholds
- protocol 当前输出 `passed=true`、`violations=[]`
- flow eval protocol 支持 scenario `sweeps`
- 增加 `configs/flow_eval_protocol_multisplit.json`
- multisplit protocol 可展开 3 个 guarded diverse variants
- multisplit protocol 当前输出 `passed=true`、`violations=[]`，并保留 `guarded_diverse_round1_n12` same-bucket diagnostic flag
- 增加 EXP-0014
- flow eval protocol 支持 `expected_checkpoints`
- flow eval protocol 支持 `require_checkpoint_compatibility`
- scorer / flow checkpoint 已写入内部 `checkpoint_metadata`
- checkpoint metadata 当前包含 training config、config hash、input fingerprints 和 provenance hash
- smoke/multisplit protocol 优先校验 checkpoint 内部 metadata，缺失时才回退到路径级检查
- 增加 EXP-0015
- 增加 checkpoint guardrail negative smoke：expected smoke checkpoint vs actual diverse checkpoint 会稳定失败
- 增加 EXP-0016
- 测试扩展到 36 个并通过
- 重新训练 smoke scorer/flow checkpoints 以包含 checkpoint_metadata
- 增加 metadata field mismatch protocol：验证细粒度字段级别 mismatch 检测
- 增加 EXP-0018
- 测试扩展到 41 个并通过

## 接下来最推荐的动作

- 基于现有 checkpoint metadata，继续补更细的 metadata/fingerprint mismatch failure case，并把 deterministic multisplit 扩展到真正 seed 维度。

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

项目已完成 `Phase 0`、Phase 1 scorer 链路、Phase 3 candidate diversity scaffold、flow eval protocol scaffold、diversity-aware sampler scaffold、thresholded eval protocol scaffold、multisplit eval protocol scaffold、checkpoint metadata-aware eval protocol scaffold 和 metadata field mismatch protocol，下一步是真正 seed protocol 和 diversity-aware matching / OT pairing。
