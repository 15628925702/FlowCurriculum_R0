# 项目状态

最后更新时间：2026-04-27

## 当前总状态

状态：`Phase 3 (Conditional Flow) 已完成 100%`

## 当前阶段

阶段：`Phase 3 完成，准备 Phase 5 ablation 实验或 Phase 2 增强`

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
- baseline synthetic task generation 支持配置化 domain mix、tool menu、menu size、call depth、constraint density、ambiguity 和 variants
- 增加 `configs/sampler_compare_diverse.json`
- frontier replay 支持可选 domain round-robin diversity
- sampler comparison summary 增加 pool diversity、domain/depth/menu distribution 和 difference explanation
- 增加 EXP-0010 实验报告
- sampler comparison 核心逻辑下沉为可复用 `flow.comparison`
- 增加 `flow.eval_protocol`
- 增加 `scripts/eval_flow_protocol.py`
- 增加 `configs/flow_eval_protocol_smoke.json`
- flow eval protocol 可聚合 base/diverse scenarios，并输出 aggregate 与 scenario flags
- 增加 EXP-0011 实验报告
- scorer / flow 数据导出和训练逻辑已下沉为可复用模块
- 增加 `scripts/train_diverse_pipeline.py`
- 增加 `configs/diverse_training_pipeline.json`
- diverse scorer checkpoint 可训练，eval rank correlation 约 0.824
- diverse flow checkpoint 可训练，all MSE 约 1.077
- flow-guided sampler 支持可选 `flow_guided_diversify_by="domain"`
- flow eval protocol 增加 `diverse_retrained` 和 `diverse_retrained_diverse_flow`
- `diverse_retrained_diverse_flow` 将 coverage entropy delta 从约 -1.082 提升到 0.0
- 增加 EXP-0012 实验报告
- flow eval protocol 支持 scenario-level criteria、protocol-level `passed` 和 `violations`
- `configs/flow_eval_protocol_smoke.json` 已配置 smoke thresholds
- protocol 当前输出 `passed=true`、`violations=[]`
- flow eval protocol 支持 scenario `sweeps`
- 增加 `configs/flow_eval_protocol_multisplit.json`
- multisplit protocol 可展开 3 个 guarded diverse variants
- multisplit protocol 当前输出 `passed=true`、`violations=[]`，并保留 `guarded_diverse_round1_n12` same-bucket diagnostic flag
- 增加 EXP-0014 实验报告
- flow eval protocol 支持 `expected_checkpoints`
- flow eval protocol 支持 `require_checkpoint_compatibility`
- scorer / flow checkpoint 已写入内部 `checkpoint_metadata`
- checkpoint metadata 当前包含 training config、config hash、input fingerprints 和 provenance hash
- smoke/multisplit protocol 优先校验 checkpoint 内部 metadata，缺失时才回退到路径级检查
- 增加 EXP-0015 实验报告
- 测试扩展到 36 个
- 重新训练 smoke scorer/flow checkpoints 以包含 checkpoint_metadata
- 增加 metadata field mismatch protocol：验证细粒度字段级别 mismatch 检测
- 增加 EXP-0018 实验报告
- 测试扩展到 41 个
- 扩展 baseline generation 增加 random_seed 支持
- 增加 seeded protocol：使用真正 random seed 维度进行 sweep
- 增加 EXP-0019 实验报告
- 测试保持 41 个通过
- 实现 `diversity_aware_pairing` 和 `_match_frontier_candidate_diversity_aware`
- 增加 `pairing_strategy` 和 `matching_strategy` 配置支持
- 增加 `diversity_weight` 参数控制 diversity penalty
- 增加 `configs/diverse_training_pipeline_diversity_aware.json`
- 增加 `configs/flow_eval_protocol_diversity_aware.json`
- diversity-aware pairing + matching 将 coverage entropy delta 从 -1.082 改善到 -0.042
- 增加 EXP-0020 实验报告
- 测试扩展到 42 个
- 实现 `ot_pairing` 使用 scipy Hungarian algorithm
- 支持 unbalanced case（padding 虚拟节点）
- 增加 `configs/diverse_training_pipeline_ot.json`
- 增加 `configs/flow_eval_protocol_ot.json`
- OT pairing + diversity-aware matching 达到 -0.042，与 diversity-aware pairing 相同
- 验证 matching strategy 是关键瓶颈
- 增加 EXP-0021 实验报告
- 测试扩展到 43 个
- 扩展 diversity 维度到 menu_size 和 constraint_count
- Penalty 权重：domain=1.0, depth=0.5, menu=0.3, constraint=0.2
- 扩展维度后效果保持稳定 -0.042
- 增加 EXP-0022 实验报告
- 测试保持 43 个通过
- 配置化 synthetic solver success_rate 和 error_distribution
- 增加 `configs/configurable_solver_smoke.json`
- 实际成功率 0.72（配置 0.7），error distribution 可配置
- 增加 EXP-0023 实验报告
- 测试保持 43 个通过
- 补充 flow 模块诊断文档，记录 pairing/matching 策略和 diversity-aware 实现
- 增加大规模 pairing 对比实验（EXP-0024）
- 验证 OT pairing 在大规模下显著优于 diversity-aware（coverage entropy delta 改善 98.3%）
- 增加 `configs/diverse_training_pipeline_large.json` 和 `configs/diverse_training_pipeline_large_ot.json`
- 增加 `configs/flow_eval_protocol_large_scale.json`
- flow sampler 支持 `matching_strategy="nearest"`
- 实现 MLP velocity field（EXP-0025）
- 增加 `MLPVelocityField` 和 `train_mlp_flow`
- 增加 `scripts/train_mlp_flow.py` 和 `configs/mlp_flow_smoke.json`
- MLP train MSE 改善 36%，但在小数据集上过拟合
- 测试保持 43 个通过
- 实现 Phase 4 Generator verbalization
- 增加 `verbalizer.blueprint_prompt` 模块
- 增加 `verbalize_blueprint()` 和 `create_task_prompt()`
- 增加 3 个 verbalizer 单元测试
- 测试扩展到 46 个
- 增加 `scripts/run_verbalized_curriculum.py`
- 增加 `configs/verbalized_smoke.json`
- verbalized curriculum 可端到端运行并输出 prompts.jsonl
- 增加 `scripts/execute_verbalized_prompts.py`
- 增加 `scripts/run_verbalized_loop.py`
- 增加 `configs/verbalized_loop_smoke.json`
- verbalized loop 可执行 prompts 并收集结果回 buffer
- 实现 MLP difficulty scorer
- 增加 `scorer.mlp_model` 模块
- 增加 `scripts/train_mlp_scorer.py`
- LearnedScorerService 支持 linear 和 MLP 模型自动检测
- 增加 `scripts/evaluate_curriculum.py`
- curriculum evaluation 可输出综合指标：success rate、domain coverage、learning curve
- 增加 `scripts/compare_curriculum_strategies.py`
- strategy comparison 可对比 baseline_only、frontier_replay、flow_guided 三种策略
- 实现 MLPBlueprintEncoder：离散 embedding + 连续 MLP
- 增加 `scripts/train_mlp_encoder.py`
- MLP encoder 输出 128-dim latent，支持 checkpoint 保存/加载
- 增加 4 个 MLP encoder 单元测试
- 测试扩展到 50 个
- 实现 ConditionalVelocityField：v_θ(z, u, h_t)
- 实现 SolverState schema：7-dim 状态特征
- 增加 4 个 conditional flow 单元测试
- 测试扩展到 54 个
- 实现 extract_solver_state：从 buffer 提取 h_t
- 增加 3 个 solver state extractor 单元测试
- 测试扩展到 57 个
- 实现 train_conditional_flow：conditional flow 训练 pipeline
- 增加 `scripts/train_conditional_flow.py`
- 增加 `configs/conditional_flow_smoke.json`
- smoke 训练：9 records，train MSE 3.46
- 集成 conditional flow 到 sampler
- sampler 支持 `LinearVelocityField | ConditionalVelocityField`
- sampler 支持可选 `solver_state` 参数
- 增加 2 个 conditional sampler 单元测试
- 测试扩展到 59 个
- Phase 3 (Conditional Flow) 完成 100%

## 正在进行

- 准备下一阶段：Phase 5 ablation 实验或 Phase 2 增强

## 下一步

1. 验证 OT 和 extended diversity dimensions 在更大规模下的优势
2. 扩展 metadata 到独立 `run_metadata.json`
3. 增加 diversity_weight 的自适应调整
4. 再考虑 PyTorch MLP velocity field

## 当前判断

当前第一版不是正式算法实现，而是“可运行、可测试、可记录、可诊断”的工程基线。它的价值是让后续 scorer、flow、verbalizer 和 eval protocol 都有稳定接入点。

- 代码已经能跑通多轮 `baseline -> blueprint -> scorer -> frontier pool -> sampler -> prompt`
- 当前 scorer 和 flow 都是启发式占位，不能当成实验结论
- flow trainer 已能从 latent pairs 训练线性速度场，主 curriculum 脚本已能加载 checkpoint 做多步 flow-guided frontier matching，flow diagnostics 已能输出 split metrics 和 trajectory JSONL，sampler comparison 已能同链路对比 replay 与 flow-guided，并输出差异解释字段；flow eval protocol 已能聚合多个 scenario、给出风险 flags，并执行 criteria pass/fail；sampler 已有第一版 domain diversity guard
- 对照 `/root/方案2/设计文档/FlowCurriculum_R0_Blueprint.pdf`，当前工程执行计划完成度约 52%，论文级方案完成度约 35%，详见 `docs/IMPLEMENTATION_GAP_ANALYSIS.md`

## 验证结果

- `pytest -q`：57 passed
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
- `PYTHONPATH=src python scripts/compare_samplers.py --config configs/sampler_compare_diverse.json`：可输出 richer comparison；frontier pool 覆盖 `calendar/logistics/travel` 和 call depth `1/3`，replay coverage entropy 约 1.082，flow-guided coverage entropy 为 -0.0，primary difference 为 `domain_mix`
- `PYTHONPATH=src python scripts/train_diverse_pipeline.py --config configs/diverse_training_pipeline.json`：可训练 diverse scorer 和 diverse flow checkpoint，并写入 `checkpoint_metadata`
- `PYTHONPATH=src python scripts/eval_flow_protocol.py --config configs/flow_eval_protocol_smoke.json`：可聚合 4 个 scenarios；`diverse_retrained` 与 `diverse_retrained_diverse_flow` 的 compatibility mode 为 `checkpoint_metadata`；protocol `passed=true`，`violations=[]`
- `PYTHONPATH=src python scripts/eval_flow_protocol.py --config configs/flow_eval_protocol_multisplit.json`：可展开 3 个 guarded diverse variants；3 个 scenario 的 compatibility mode 均为 `checkpoint_metadata`；protocol `passed=true`，`violations=[]`，`guarded_diverse_round1_n12` 保留 same-bucket flag
- `PYTHONPATH=src python scripts/eval_flow_protocol.py --config configs/flow_eval_protocol_checkpoint_guardrail.json`：故意错配 expected smoke checkpoint 与 actual diverse checkpoint；protocol `passed=false`，并给出 `require_checkpoint_compatibility` 与 `require_checkpoint_metadata_mode` violation
- `PYTHONPATH=src python scripts/eval_flow_protocol.py --config configs/flow_eval_protocol_checkpoint_metadata_guardrail.json`：expected scorer checkpoint 保持一致、expected flow checkpoint 指向旧 smoke artifact；protocol 因 expected flow checkpoint 缺 metadata 而回退到 `path` mode，并报告 `matched_fields=["scorer_checkpoint.path"]`、`mismatched_fields=["flow_checkpoint.path"]`
- `PYTHONPATH=src python scripts/eval_flow_protocol.py --config configs/flow_eval_protocol_metadata_field_mismatch.json`：三个 scenario 均在 `checkpoint_metadata` mode 下检测到细粒度字段 mismatch（run_name、training_config_hash、provenance_hash、input_fingerprints）；protocol `passed=false`
- `PYTHONPATH=src python scripts/eval_flow_protocol.py --config configs/flow_eval_protocol_seeded.json`：3 个 seed 产生不同 frontier pool entropy（1.36 到 1.70）和 primary difference
- `PYTHONPATH=src python scripts/train_diverse_pipeline.py --config configs/diverse_training_pipeline_diversity_aware.json`：可训练 diversity-aware flow checkpoint，all MSE 约 1.66
- `PYTHONPATH=src python scripts/eval_flow_protocol.py --config configs/flow_eval_protocol_diversity_aware.json`：diversity-aware pairing + matching 将 coverage entropy delta 从 -1.082 改善到 -0.042
- `PYTHONPATH=src python scripts/train_diverse_pipeline.py --config configs/diverse_training_pipeline_ot.json`：可训练 OT flow checkpoint，all MSE 约 1.66
- `PYTHONPATH=src python scripts/eval_flow_protocol.py --config configs/flow_eval_protocol_ot.json`：OT pairing + diversity-aware matching 达到 -0.042，与 diversity-aware pairing 相同
- `PYTHONPATH=src python scripts/run_verbalized_curriculum.py configs/verbalized_smoke.json`：可输出 5 条 verbalized prompts，每条包含 prompt、task_id、round_id 和 metadata
- `PYTHONPATH=src python scripts/execute_verbalized_prompts.py runs/verbalized_smoke/prompts.jsonl`：可执行 5 条 prompts，全部成功
- `PYTHONPATH=src python scripts/run_verbalized_loop.py configs/verbalized_loop_smoke.json`：可运行完整闭环，3 轮共执行 10 条 verbalized tasks，全部成功
- `PYTHONPATH=src python scripts/train_mlp_scorer.py configs/mlp_scorer_smoke.json`：可训练 MLP scorer，25 samples，train MSE 0.09737
- `PYTHONPATH=src python scripts/evaluate_curriculum.py runs/verbalized_loop_smoke/buffer.jsonl`：可输出 curriculum evaluation，overall success rate 0.85，learning curve 从 0.6 提升到 0.85
- `PYTHONPATH=src python scripts/compare_curriculum_strategies.py configs/strategy_comparison_smoke.json`：可对比三种策略，baseline_only 0.80，frontier_replay 0.85，flow_guided 0.85，curriculum 策略提升 +6.25%
- 关键 summary JSON 已包含 `metadata.config`、`metadata.git.commit`、`metadata.git.dirty` 和 `metadata.command`
- scorer / flow checkpoint JSON 已包含 `checkpoint_metadata.run_name`
- scorer / flow checkpoint JSON 已包含 `checkpoint_metadata.training_config_hash`
- scorer / flow checkpoint JSON 已包含 `checkpoint_metadata.input_fingerprints`
- scorer / flow checkpoint JSON 已包含 `checkpoint_metadata.provenance_hash`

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
- comparison report 可输出 pool diversity 和 sampler difference explanation
- flow eval protocol 可聚合多个 scenario
- flow-guided sampler 可选择 domain diversity guard
- flow eval protocol 可输出 thresholded pass/fail
- flow eval protocol 支持 deterministic sweeps / multisplit smoke
- flow eval protocol 支持 checkpoint compatibility criteria
- checkpoint compatibility 优先使用 checkpoint 内部 metadata / fingerprint

以下 run metadata 条件已满足：

- runs 输出包含 config snapshot
- runs 输出包含 git commit 和 dirty 状态
- runs 输出包含 command metadata

进入下一步 diversity-aware matching / seed protocol 的条件：

- eval protocol 不再只依赖单次 smoke split：已初步满足
- frontier pool 有足够 candidate diversity：已在 `configs/sampler_compare_diverse.json` 初步满足
- comparison report 能解释 replay 与 flow-guided 的差异来源：已初步满足
- richer distribution 有匹配 checkpoint：已初步满足
- sampler-level diversity guard 可缓解 domain collapse：已初步满足
- protocol thresholds：已初步满足
- multisplit smoke：已初步满足
- checkpoint metadata / fingerprint：已满足
- checkpoint compatibility：已满足
- checkpoint guardrail negative smoke：已满足
- checkpoint metadata guardrail boundary：已满足
