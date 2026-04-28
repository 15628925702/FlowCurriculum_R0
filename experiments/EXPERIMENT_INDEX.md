# 实验索引

## 说明

每次实验都应新增一份报告到 `experiments/reports/`，并在这里登记。

## 当前状态

已完成 smoke scaffold、scorer 数据/训练/评估、flow pair/trainer scaffold、第一版 flow-guided sampler 集成、flow diagnostics smoke、sampler comparison smoke、run metadata smoke、diverse sampler comparison smoke、第一版 flow eval protocol smoke、diverse retraining / diversity guard smoke、thresholded eval protocol smoke、multisplit eval protocol smoke、checkpoint metadata-aware compatibility smoke、checkpoint guardrail negative smoke、checkpoint metadata guardrail boundary smoke、metadata field mismatch protocol、seeded protocol、diversity-aware matching、OT pairing、extended diversity dimensions、configurable solver、大规模 pairing 对比实验、MLP velocity field、blueprint verbalization smoke、verbalized curriculum loop、MLP difficulty scorer、curriculum evaluation metrics、curriculum strategy comparison、MLP blueprint encoder、conditional flow with solver state、solver state extractor、conditional flow training pipeline、conditional flow sampler integration、pairwise ranking loss scorer、ablation study framework、integrated ablation study、curriculum metrics integration、curriculum phase portrait、phase 2 enhancement、ablation comparison、tool r0 baseline、llm api integration 和 flowcurriculum grpo。Phase 1 (Tool-R0 Baseline) 进度 95%，Phase 2 (Richer Scorer) 进度 80%，Phase 3 (Conditional Flow) 已完成 100%，Phase 4 (Verbalization) 进度 60%，Phase 5 (Experiments) 进度 85%。

## 登记格式

| 实验 ID | 日期 | 主题 | 配置 | 结果一句话 | 报告文件 |
|---|---|---|---|---|---|
| EXP-0001 | 2026-04-26 | 第一版 smoke scaffold | `configs/smoke.json` | 端到端 scaffold 可运行，frontier sampler 可输出 prompt 和课程指标 | `experiments/reports/EXP-0001_smoke_scaffold.md` |
| EXP-0002 | 2026-04-26 | scorer 数据导出 smoke | `configs/smoke.json` | 可从多轮 baseline buffer 导出 feature/label JSONL | `experiments/reports/EXP-0002_scorer_data_export.md` |
| EXP-0003 | 2026-04-26 | learned scorer smoke | `configs/scorer_smoke.json` | linear scorer 可训练、可评估、可作为 flow curriculum scorer 服务加载 | `experiments/reports/EXP-0003_learned_scorer_smoke.md` |
| EXP-0004 | 2026-04-26 | flow pair export smoke | `configs/flow_pair_smoke.json` | 可用 learned scorer 构建 source/frontier pools 并导出 latent pairs | `experiments/reports/EXP-0004_flow_pair_export.md` |
| EXP-0005 | 2026-04-26 | flow trainer smoke | `configs/flow_train_smoke.json` | latent pairs 可转成 flow training records，并训练线性速度场 checkpoint | `experiments/reports/EXP-0005_flow_trainer_smoke.md` |
| EXP-0006 | 2026-04-26 | flow-guided sampler smoke | `configs/smoke_learned.json` | 主 curriculum 脚本可加载 flow checkpoint，并输出 flow-guided samples 与 trajectory diagnostics | `experiments/reports/EXP-0006_flow_guided_sampler_smoke.md` |
| EXP-0007 | 2026-04-26 | flow diagnostics smoke | `configs/flow_train_smoke.json` | flow trainer 可输出 train/eval diagnostics，trajectory 可导出为 JSONL | `experiments/reports/EXP-0007_flow_diagnostics_smoke.md` |
| EXP-0008 | 2026-04-26 | sampler comparison smoke | `configs/sampler_compare_smoke.json` | 多步 flow-guided sampler 与 frontier replay 可在同一链路下对比，当前 smoke 指标相同 | `experiments/reports/EXP-0008_sampler_comparison_smoke.md` |
| EXP-0009 | 2026-04-26 | run metadata smoke | 多配置 | 关键 run summary 已包含 config、git commit、dirty 状态和 command metadata | `experiments/reports/EXP-0009_run_metadata_smoke.md` |
| EXP-0010 | 2026-04-26 | diverse sampler comparison smoke | `configs/sampler_compare_diverse.json` | richer synthetic config 产生跨 domain/depth frontier pool，comparison 可解释 replay 与 flow-guided 的 domain/depth 差异 | `experiments/reports/EXP-0010_diverse_sampler_comparison.md` |
| EXP-0011 | 2026-04-26 | flow eval protocol smoke | `configs/flow_eval_protocol_smoke.json` | protocol 聚合 base/diverse scenarios，并标记低多样性与 flow entropy drop 风险 | `experiments/reports/EXP-0011_flow_eval_protocol_smoke.md` |
| EXP-0012 | 2026-04-26 | diverse retraining and flow diversity guard | `configs/diverse_training_pipeline.json`, `configs/flow_eval_protocol_smoke.json` | diverse checkpoint 可训练，domain diversity guard 消除了 retrained scenario 的 coverage entropy drop | `experiments/reports/EXP-0012_diverse_retraining_diversity_guard.md` |
| EXP-0013 | 2026-04-26 | thresholded flow eval protocol | `configs/flow_eval_protocol_smoke.json` | protocol 支持 scenario criteria、顶层 passed 和 violations，当前 smoke protocol 通过 | `experiments/reports/EXP-0013_thresholded_flow_eval_protocol.md` |
| EXP-0014 | 2026-04-26 | multisplit flow eval protocol | `configs/flow_eval_protocol_multisplit.json` | scenario sweeps 展开 3 个 guarded diverse variants，protocol 通过并保留 same-bucket 诊断 flag | `experiments/reports/EXP-0014_multisplit_flow_eval_protocol.md` |
| EXP-0015 | 2026-04-26 | checkpoint compatibility protocol | `configs/flow_eval_protocol_smoke.json`, `configs/flow_eval_protocol_multisplit.json` | protocol 可优先校验 checkpoint 内部 metadata / fingerprint，并在缺失 metadata 时回退到路径检查 | `experiments/reports/EXP-0015_checkpoint_compatibility_protocol.md` |
| EXP-0016 | 2026-04-26 | checkpoint guardrail failure | `configs/flow_eval_protocol_checkpoint_guardrail.json` | protocol 可在 expected checkpoint 与 actual checkpoint 错配时稳定失败，并输出 mismatch 诊断 | `experiments/reports/EXP-0016_checkpoint_guardrail_failure.md` |
| EXP-0017 | 2026-04-26 | checkpoint metadata guardrail boundary | `configs/flow_eval_protocol_checkpoint_metadata_guardrail.json` | 当 expected checkpoint 缺 metadata 时，protocol 会回退到路径模式，并对部分匹配/部分错配给出清晰诊断 | `experiments/reports/EXP-0017_checkpoint_metadata_guardrail_boundary.md` |
| EXP-0018 | 2026-04-26 | metadata field mismatch protocol | `configs/flow_eval_protocol_metadata_field_mismatch.json` | protocol 能在 checkpoint_metadata mode 下检测细粒度字段级别 mismatch（run_name、training_config_hash、provenance_hash、input_fingerprints） | `experiments/reports/EXP-0018_metadata_field_mismatch_protocol.md` |
| EXP-0019 | 2026-04-26 | seeded protocol | `configs/flow_eval_protocol_seeded.json` | 增加真正 random seed 维度，不同 seed 产生不同 frontier pool entropy 和 primary difference | `experiments/reports/EXP-0019_seeded_protocol.md` |
| EXP-0020 | 2026-04-26 | diversity-aware matching | `configs/flow_eval_protocol_diversity_aware.json` | diversity-aware pairing + matching 将 coverage entropy delta 从 -1.082 改善到 -0.042，改善幅度约 96% | `experiments/reports/EXP-0020_diversity_aware_matching.md` |
| EXP-0021 | 2026-04-26 | OT pairing | `configs/flow_eval_protocol_ot.json` | OT pairing + diversity-aware matching 达到 -0.042，与 diversity-aware pairing 相同；matching strategy 是关键瓶颈 | `experiments/reports/EXP-0021_ot_pairing.md` |
| EXP-0022 | 2026-04-26 | extended diversity dimensions | `configs/flow_eval_protocol_diversity_aware.json` | 扩展 diversity 维度到 menu_size 和 constraint_count，效果保持稳定 -0.042 | `experiments/reports/EXP-0022_extended_diversity_dimensions.md` |
| EXP-0023 | 2026-04-26 | configurable solver | `configs/configurable_solver_smoke.json` | 配置化 success_rate 和 error_distribution，实际成功率 0.72（配置 0.7） | `experiments/reports/EXP-0023_configurable_solver.md` |
| EXP-0024 | 2026-04-26 | large scale pairing comparison | `configs/flow_eval_protocol_large_scale.json` | OT pairing 在大规模下显著优于 diversity-aware 和 nearest，coverage entropy delta 改善 98.3% | `experiments/reports/EXP-0024_large_scale_pairing_comparison.md` |
| EXP-0025 | 2026-04-26 | MLP velocity field | `configs/mlp_flow_smoke.json` | 实现 MLP velocity field，train MSE 改善 36%，但在小数据集上过拟合（eval MSE 退化 182%） | `experiments/reports/EXP-0025_mlp_velocity_field.md` |
| EXP-0026 | 2026-04-26 | blueprint verbalization smoke | 单元测试 | blueprint-to-prompt 转换可运行，基于 domain 的模板映射工作正常 | `experiments/reports/EXP-0026_blueprint_verbalization_smoke.md` |
| EXP-0027 | 2026-04-26 | verbalized curriculum loop | `configs/verbalized_loop_smoke.json` | 完整闭环可运行：baseline -> flow-guided sampling -> verbalization -> execution -> buffer，10 条 verbalized tasks 全部成功执行 | `experiments/reports/EXP-0027_verbalized_curriculum_loop.md` |
| EXP-0028 | 2026-04-26 | MLP difficulty scorer | `configs/mlp_scorer_smoke.json` | 实现 MLP difficulty scorer，25 samples，train MSE 0.09737 | `experiments/reports/EXP-0028_mlp_difficulty_scorer.md` |
| EXP-0029 | 2026-04-26 | curriculum evaluation metrics | buffer 评估 | 实现 curriculum evaluation，learning curve 从 0.60 提升到 0.85，flow-guided success rate 1.00 vs baseline 0.80 | `experiments/reports/EXP-0029_curriculum_evaluation_metrics.md` |
| EXP-0030 | 2026-04-26 | curriculum strategy comparison | `configs/strategy_comparison_smoke.json` | 对比三种策略，baseline_only 0.80，frontier_replay 0.85，flow_guided 0.85，curriculum 提升 +6.25% | `experiments/reports/EXP-0030_curriculum_strategy_comparison.md` |
| EXP-0031 | 2026-04-27 | MLP blueprint encoder | `configs/mlp_encoder_smoke.json` | 实现混合架构 encoder (embedding + MLP)，输出 128-dim latent，为 conditional flow 铺路 | `experiments/reports/EXP-0031_mlp_blueprint_encoder.md` |
| EXP-0032 | 2026-04-27 | conditional flow with solver state | 新增模块 | 实现 v_θ(z, u, h_t) 条件速度场，包含 Solver 状态，Phase 3 核心创新 | `experiments/reports/EXP-0032_conditional_flow_with_solver_state.md` |
| EXP-0033 | 2026-04-27 | solver state extractor | 新增函数 | 从 buffer 提取 Solver 状态 h_t，完成 conditional flow 数据链路 | `experiments/reports/EXP-0033_solver_state_extractor.md` |
| EXP-0034 | 2026-04-27 | conditional flow training pipeline | `configs/conditional_flow_smoke.json` | 实现 conditional flow 训练 pipeline，9 records，train MSE 3.46 | `experiments/reports/EXP-0034_conditional_flow_training_pipeline.md` |
| EXP-0035 | 2026-04-27 | conditional flow sampler integration | 测试 | 集成 conditional flow 到 sampler，支持动态 solver state，Phase 3 完成 100% | `experiments/reports/EXP-0035_conditional_flow_sampler_integration.md` |
| EXP-0036 | 2026-04-27 | pairwise ranking loss scorer | `configs/scorer_ranking_smoke.json` | 实现 pairwise ranking loss，train rank corr 0.843，Phase 2 增强开始 | `experiments/reports/EXP-0036_pairwise_ranking_loss_scorer.md` |
| EXP-0037 | 2026-04-27 | ablation study framework | `scripts/run_ablation_study.py` | 实现 6 个关键 ablation 框架，Phase 5 实验基础设施 | `experiments/reports/EXP-0037_ablation_study_framework.md` |
| EXP-0038 | 2026-04-27 | integrated ablation study | `scripts/run_ablation_study.py` | 集成真实 curriculum 运行和指标收集，自动化 ablation 实验 | `experiments/reports/EXP-0038_integrated_ablation_study.md` |
| EXP-0039 | 2026-04-27 | curriculum metrics integration | `src/flowcurriculum_r0/metrics/curriculum_metrics.py` | 实现 4 个 curriculum-centric 指标并集成到 ablation 框架，learning_gain_efficiency 0.0165 | `experiments/reports/EXP-0039_curriculum_metrics_integration.md` |
| EXP-0040 | 2026-04-27 | curriculum phase portrait | `src/flowcurriculum_r0/visualization/` | 实现 phase portrait 和 latent trajectory 可视化，ablation study 自动生成图表 | `experiments/reports/EXP-0040_curriculum_phase_portrait.md` |
| EXP-0041 | 2026-04-27 | phase 2 enhancement | `src/flowcurriculum_r0/scorer/passk_features.py`, `src/flowcurriculum_r0/metrics/semantic_reliability.py` | 实现 pass@K entropy 特征和 semantic reliability 指标，Phase 2 完成 80% | `experiments/reports/EXP-0041_phase2_enhancement.md` |
| EXP-0042 | 2026-04-27 | ablation comparison | `src/flowcurriculum_r0/experiments/comparison.py` | 实现 ablation 结果对比分析、自动报告生成和论文图表脚本 | `experiments/reports/EXP-0042_ablation_comparison.md` |
| EXP-0043 | 2026-04-27 | tool r0 baseline | `src/flowcurriculum_r0/baseline/llm_generator.py`, `llm_solver.py`, `verifier.py` | 实现 LLM-based Tool-R0 baseline loop，3 rounds × 10 tasks，100% acceptance | `experiments/reports/EXP-0043_tool_r0_baseline.md` |
| EXP-0044 | 2026-04-27 | llm api integration | `src/flowcurriculum_r0/baseline/llm_api.py` | 集成真实 OpenAI API，自动降级保护，acceptance rate 75% | `experiments/reports/EXP-0044_llm_api_integration.md` |
| EXP-0045 | 2026-04-27 | flowcurriculum grpo | `src/flowcurriculum_r0/trainer/grpo_trainer.py`, `verbalizer/generator_bridge.py` | 实现完整 FlowCurriculum 循环（Generator + Solver + Verifier + GRPO），3 rounds 成功运行 | `experiments/reports/EXP-0045_flowcurriculum_grpo.md` |
| EXP-0050 | 2026-04-28 | stage2 tool-use implementation | `src/flowcurriculum_r0/tools/`, `baseline/llm_*`, `baseline/verifier.py` | 接入 tool-use 任务与模拟 API，建立完整工具调用基础设施 | `experiments/reports/EXP-0050_stage2_tool_use_implementation.md` |
| EXP-0051 | 2026-04-28 | mid-tier conference ready assessment | 多配置与报告 | 评估当前系统离中等会议投稿标准的距离，并整理实验缺口 | `experiments/reports/EXP-0051_mid_tier_conference_ready.md` |
| EXP-0052 | 2026-04-28 | complete loop Qwen smoke | `configs/flowcurriculum_complete_test.json` | complete-loop 主线在本地 Qwen 服务下跑通，100 tasks 中 68 accepted | `experiments/reports/EXP-0052_complete_loop_qwen_smoke.md` |
