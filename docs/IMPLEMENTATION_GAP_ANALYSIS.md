# FlowCurriculum-R0 Implementation Gap Analysis

最后更新时间：2026-04-26

## 对照来源

- `/root/方案2/设计文档/FlowCurriculum_R0_Blueprint.pdf`
- `/root/方案2/设计文档/FlowCurriculum_R0_执行计划表.md`
- `/root/方案2/设计文档/FlowCurriculum_R0_详细代码落实计划表.md`

## 当前完成度判断

按工程执行计划口径：约 `42%`。

按论文级方案口径：约 `29%`。

差异原因：当前仓库已经把 Phase 0-3 的低风险 scaffold 跑通，包括 scorer、blueprint latent pair、flow trainer、flow-guided sampler、diagnostics、sampler comparison、run metadata、candidate diversity、第一版 flow eval protocol、diverse retraining 和 sampler-level diversity guard。但 PDF 里的正式方案还要求真实 Tool-R0 风格 Generator/Solver/Verifier/GRPO、MLP conditional flow、OT pairing、严格实验、消融和可视化，这些还没有完成。

## 阶段对照

| 阶段 | 设计文档目标 | 当前状态 | 完成度 |
|---|---|---|---:|
| Phase 0 | repo、配置、schema、日志规范 | 已完成基础 repo、schema、配置；已补 run metadata | 90% |
| Phase 1 | 可控 Tool-R0 baseline、buffer、错误分类、blueprint | synthetic baseline 已跑通；还不是真实 Generator/Solver/Verifier | 55% |
| Phase 2 | richer difficulty scorer | feature/label/export/train/eval/service 已有；仍是线性 smoke，无 pass@K 多采样、无 ranking loss | 45% |
| Phase 3 | blueprint latent flow | pair、training records、linear velocity、diagnostics、sampler comparison、candidate diversity、flow eval protocol、diverse checkpoint、domain diversity guard 已有；无 OT/MLP/conditioned ht | 52% |
| Phase 4 | flow -> verbalizer -> verifier -> Solver 闭环 | summary prompt scaffold 已有；未接真实 Generator、Verifier、GRPO | 15% |
| Phase 5 | 主实验、消融、相图、论文图 | 只有 smoke reports；无正式 benchmark/ablation/phase portrait | 5% |
| Phase 6 | 高阶扩展判断 | 未开始 | 0% |

## 已经具备的能力

- 多轮 synthetic baseline 可运行。
- task buffer 可记录 tasks、executions、blueprints、features、labels、latent pairs、flow records。
- blueprint schema 覆盖规格、结构、语言、验证特征。
- learned scorer smoke 可训练和评估。
- source/frontier pools 可构造。
- latent pairs 与 flow training records 可导出。
- linear velocity field 可训练、保存、加载。
- flow-guided sampler 可加载 checkpoint 并多步 latent integration。
- flow diagnostics 可输出 train/eval/all metrics 和 trajectory JSONL。
- `frontier_replay` 与 `flow_guided` 可同链路比较。
- 关键 run summary 已包含 config snapshot、git commit、dirty 状态和 command metadata。
- baseline task generation 可配置 domain mix、tool menu、menu size、call depth、constraint density、ambiguity 和 variants。
- sampler comparison 可输出 pool diversity 和 difference explanation。
- flow eval protocol 可聚合 base/diverse scenarios 并输出 scenario flags。
- richer synthetic distribution 可重训 scorer / flow checkpoint。
- flow-guided sampler 有可选 domain diversity guard，可在当前 protocol 中消除 domain collapse。

## 主要缺口

- baseline 仍是 synthetic scaffold，不是真实 Tool-R0 的 Generator/Solver/Verifier/GRPO。
- scorer 仍是线性模型，特征是代理信号；缺少 pass@K、多采样 entropy、pairwise ranking、MLP。
- blueprint encoder 仍是 deterministic numeric/hash encoder，不是混合 embedding + MLP。
- pairing 只有 nearest，没有 OT 或 bucket-wise OT。
- flow model 是标准库线性速度场，不是 `v_theta(z, u, h_t)` conditional residual MLP。
- flow sampling 仍是 nearest frontier candidate matching，不是 blueprint latent decoder。
- domain diversity guard 是 sampler-level 诊断机制，不是正式 diversity-aware flow 或 OT pairing。
- verbalizer 只是 summary prompt，没有 Generator bridge、control tokens 或 soft prompts。
- eval protocol 仍是 smoke protocol，没有正式 benchmark、消融、saturation delay、learning gain efficiency。
- richer synthetic distribution 下虽然已有匹配 checkpoint，但 greedy nearest matching 仍会 domain collapse；EXP-0012 表明 sampler-level guard 可缓解，但还不是正式方法。

## 下一步优先级

1. 给 flow eval protocol 增加 pass/fail threshold。
2. 增加多 split / 多 seed protocol scenarios。
3. 设计更原则化的 diversity-aware matching 或 OT pairing。
4. 进一步配置化 synthetic solver 成功率和 error distribution。

## 当前判断

当前项目已经从“纸面方案”推进到“可运行、可测试、可追溯的工程基线”。它还不是论文系统，也不能证明 FlowCurriculum-R0 的效果优于 Tool-R0；但它已经具备继续验证方案核心假设的最低工程闭环。
