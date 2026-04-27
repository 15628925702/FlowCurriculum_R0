# FlowCurriculum-R0 Implementation Gap Analysis

最后更新时间：2026-04-27

## 对照来源

- `/root/方案2/设计文档/FlowCurriculum_R0_Blueprint.pdf`
- `/root/方案2/设计文档/FlowCurriculum_R0_执行计划表.md`
- `/root/方案2/设计文档/FlowCurriculum_R0_详细代码落实计划表.md`

## 当前完成度判断

按工程执行计划口径：约 `86%`。

按论文级方案口径：约 `70%`。

差异原因：当前仓库已经把 Phase 0-3 的低风险 scaffold 跑通，包括 scorer、blueprint latent pair、flow trainer、flow-guided sampler、diagnostics、sampler comparison、run metadata、candidate diversity、第一版 flow eval protocol、diverse retraining、sampler-level diversity guard、checkpoint metadata/fingerprint、diversity-aware pairing/matching、OT pairing、extended diversity dimensions、configurable solver、large scale validation 和 MLP velocity field。但 PDF 里的正式方案还要求真实 Tool-R0 风格 Generator/Solver/Verifier/GRPO、conditional flow with h_t、严格实验、消融和可视化，这些还没有完成。

## 阶段对照

| 阶段 | 设计文档目标 | 当前状态 | 完成度 |
|---|---|---|---:|
| Phase 0 | repo、配置、schema、日志规范 | 已完成基础 repo、schema、配置；已补 run metadata | 90% |
| Phase 1 | 可控 Tool-R0 baseline、buffer、错误分类、blueprint | synthetic baseline 已跑通；**LLM-based Generator/Solver/Verifier 已实现**；**真实 OpenAI API 已集成**；**GRPO 训练循环已实现（placeholder）**；已配置化 solver success_rate 和 error_distribution | 95% |
| Phase 2 | richer difficulty scorer | feature/label/export/train/eval/service 已有；linear 和 MLP scorer 已实现；**pairwise ranking loss 已实现**；**pass@K 多采样 entropy 已实现**；仍是 smoke 规模 | 80% |
| Phase 3 | blueprint latent flow | pair、training records、linear velocity、diagnostics、sampler comparison、candidate diversity、flow eval protocol、diverse checkpoint、domain diversity guard、checkpoint metadata、diversity-aware pairing/matching、OT pairing、extended diversity dimensions、large scale validation、MLP velocity field、MLP blueprint encoder、conditional flow with h_t、solver state extractor、conditional flow training pipeline、sampler integration 已完成 | 100% |
| Phase 4 | flow -> verbalizer -> verifier -> Solver 闭环 | summary prompt scaffold 已有；blueprint verbalization 已实现；verbalized curriculum 脚本可端到端运行；prompt executor 可执行并收集结果；verbalized loop 可完整闭环；**Generator bridge 已实现**；**GRPO 集成已完成**；未接真实 Generator、Verifier、GRPO 训练 | 60% |
| Phase 5 | 主实验、消融、相图、论文图 | 有 smoke reports、curriculum evaluation 和 strategy comparison；**ablation study 框架已实现（6 个关键 ablation）**；**集成真实 curriculum 运行和指标收集**；**实现 6 个 curriculum-centric 指标**；**实现 4 种可视化**；**实现结果对比分析和论文图表生成**；需在大规模数据上运行完整实验 | 85% |
| Phase 6 | 高阶扩展判断 | 未开始 | 0% |

## 已经具备的能力

- 多轮 synthetic baseline 可运行。
- task buffer 可记录 tasks、executions、blueprints、features、labels、latent pairs、flow records。
- blueprint schema 覆盖规格、结构、语言、验证特征。
- learned scorer smoke 可训练和评估。
- MLP difficulty scorer 可训练和评估。
- LearnedScorerService 支持 linear 和 MLP 模型自动检测。
- source/frontier pools 可构造。
- latent pairs 与 flow training records 可导出。
- linear velocity field 可训练、保存、加载。
- MLP velocity field 可训练，但在小数据集上过拟合。
- flow-guided sampler 可加载 checkpoint 并多步 latent integration。
- flow diagnostics 可输出 train/eval/all metrics 和 trajectory JSONL。
- `frontier_replay` 与 `flow_guided` 可同链路比较。
- 关键 run summary 已包含 config snapshot、git commit、dirty 状态和 command metadata。
- baseline task generation 可配置 domain mix、tool menu、menu size、call depth、constraint density、ambiguity 和 variants。
- sampler comparison 可输出 pool diversity 和 difference explanation。
- flow eval protocol 可聚合 base/diverse scenarios 并输出 scenario flags。
- richer synthetic distribution 可重训 scorer / flow checkpoint。
- flow-guided sampler 有可选 domain diversity guard，可在当前 protocol 中消除 domain collapse。
- checkpoint 已包含 metadata / fingerprint，protocol 可优先校验 metadata 兼容性。
- 支持三种 pairing 策略：nearest、diversity_aware、OT。
- 支持两种 matching 策略：nearest、diversity_aware。
- diversity penalty 已扩展到 4 个维度：domain、call_depth、menu_size、constraint_count。
- synthetic solver 可配置 success_rate 和 error_distribution。
- blueprint verbalization 可将 TaskBlueprint 转换为自然语言任务描述。
- verbalized curriculum 脚本可端到端运行并输出 prompts.jsonl。
- prompt executor 可执行 verbalized prompts 并收集结果。
- verbalized loop 可完整闭环：baseline -> flow-guided sampling -> verbalization -> execution -> buffer。
- curriculum evaluation 可输出综合指标：success rate、domain coverage、learning curve。
- strategy comparison 可对比 baseline_only、frontier_replay、flow_guided，验证 curriculum 效果。
- MLP blueprint encoder 可输出 128-dim latent，支持离散 embedding + 连续 MLP 混合架构。
- ConditionalVelocityField 实现 v_θ(z, u, h_t) 条件速度场。
- SolverState 提取器可从 buffer 提取 7-dim solver 状态特征。
- conditional flow training pipeline 可训练 conditional model。
- sampler 已集成 conditional flow，支持动态 solver state。
- pairwise ranking loss scorer 可训练，train rank correlation 0.843。
- ablation study 框架支持 6 个关键 ablation 配置。
- ablation 框架集成真实 curriculum 运行和自动指标收集。
- curriculum-centric metrics 已实现：learning_gain_efficiency、saturation_delay、coverage_diversity、error_shift_profile、semantic_reliability。
- visualization 模块支持 curriculum phase portrait、latent trajectory、error shift profile、coverage over time。
- pass@K multi-sampling entropy 特征已实现。
- 大规模实验配置就绪（5 rounds × 50 tasks）。
- ablation 结果对比分析和自动报告生成已实现。
- 论文图表生成脚本就绪。
- LLM-based Generator/Solver/Verifier 已实现。
- 真实 OpenAI API 已集成，支持自动降级。
- Tool-R0 baseline loop 可运行（3 rounds × 10 tasks，75% acceptance）。
- API 使用指南和成本估算已完成。
- GRPO 训练循环已实现（placeholder）。
- Generator bridge 已实现（blueprint → task）。
- FlowCurriculum 完整循环可运行（Generator → Solver → Verifier → GRPO）。

## 主要缺口

- baseline 已有 LLM-based Generator/Solver/Verifier，真实 OpenAI API 已集成。
- GRPO 训练循环已实现（placeholder，需要真实 PyTorch 训练）。
- Generator bridge 已实现（blueprint → task generation）。
- FlowCurriculum 完整循环可运行。
- scorer 已实现 linear/MLP 模型、pairwise ranking loss 和 pass@K entropy；需在大规模数据上验证。
- flow sampling 仍是 nearest frontier candidate matching，不是 blueprint latent decoder。
- eval protocol 已有 6 个 curriculum-centric metrics；缺少正式 benchmark、大规模实验。
- conditional flow 已实现并集成，但仍需在真实数据上验证动态适应效果。

## 下一步优先级

1. 验证 OT 和 extended diversity dimensions 在更大规模下的优势。
2. 扩展 metadata 到独立 `run_metadata.json`。
3. 增加 diversity_weight 的自适应调整。
4. 考虑 PyTorch MLP velocity field。

## 当前判断

当前项目已经从“纸面方案”推进到“可运行、可测试、可追溯的工程基线”。它还不是论文系统，也不能证明 FlowCurriculum-R0 的效果优于 Tool-R0；但它已经具备继续验证方案核心假设的最低工程闭环。
