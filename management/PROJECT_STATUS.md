# 项目状态

最后更新时间：2026-04-28

## 当前总状态

状态：`阶段 2 完成 - Tool-Use 系统已实现，大规模实验运行中`

## 当前阶段

阶段：`阶段 2: 修复到顶会水平 - Tool-Use 系统实现完成`

## 最新进展（2026-04-28）

### 阶段 2: Tool-Use 系统实现

**已完成**:
- ✓ 实现 10 个真实 Tool API（restaurant, travel 领域）
- ✓ 实现 API 模拟器（支持所有 API）
- ✓ 实现工具调用解析器（支持多种格式）
- ✓ 修改 Generator 生成 tool-use 任务
- ✓ 修改 Solver 输出工具调用
- ✓ 修改 Verifier 验证工具调用
- ✓ 集成到 flowcurriculum_loop
- ✓ 小规模测试通过（20 tasks, 35% 接受率）
- ⏳ 大规模实验运行中（500 tasks）

**小规模测试结果**:
```json
{
  "total_tasks": 20,
  "accepted_tasks": 7,
  "acceptance_rate": 0.35
}
```

**技术实现**:
1. **Tool API 定义** (api_definitions.py):
   - 10 个 API: search_restaurants, book_table, check_availability, get_menu, search_flights, book_flight, search_hotels, book_hotel, get_weather, calculate_distance
   - 每个 API 包含完整的参数定义和返回值说明

2. **API 模拟器** (api_simulator.py):
   - 模拟真实 API 执行
   - 返回合理的模拟数据
   - 包含错误处理
   - 支持随机种子保证可复现性

3. **工具调用解析器** (parser.py):
   - 支持 XML 格式: `<tool>api_name(param1="value1")</tool>`
   - 支持 JSON 格式: `{"tool": "api_name", "params": {...}}`
   - 支持函数格式: `api_name(param1="value1")`

4. **Generator/Solver/Verifier 修改**:
   - 添加 `use_tools` 参数
   - Generator 生成需要工具调用的任务
   - Solver 输出工具调用格式
   - Verifier 解析、执行、验证工具调用

## 已完成

### Phase 0-5 核心系统（100%）
- ✓ 完整的 FlowCurriculum 系统框架
- ✓ LLM-based Generator/Solver/Verifier
- ✓ Flow-guided curriculum sampling
- ✓ Richer difficulty scorer with ranking loss
- ✓ OT-based task pairing
- ✓ Control tokens and soft prompts
- ✓ PyTorch GRPO trainer
- ✓ Ablation study framework (6 ablations)
- ✓ Curriculum metrics (4 metrics)
- ✓ Benchmark suite (60 tasks)
- ✓ 500 tasks 大规模实验
- ✓ 论文图表生成
- ✓ 代码上传 GitHub

### 项目统计
- 实验报告: 49 个
- Python 模块: 83 个
- 代码行数: ~8500 行
- GitHub: https://github.com/15628925702/FlowCurriculum_R0.git

## 核心问题（需要修复）

### 实验结果不可发表
1. ✗ 100% 成功率（不合理，应该 60-80%）
2. ✗ 所有 ablation 完全相同（无法证明方法有效性）
3. ✗ 任务类型错误（项目管理任务 vs tool-use）
4. ✗ 验证器过于宽松（总是返回成功）

**根本原因**: 系统框架完整，但缺少真实的 tool-use 场景。

## 正在进行

- 准备修复实验结果（两阶段计划）
  - 阶段 1: 修复到可发表状态（1 天）
  - 阶段 2: 修复到顶会水平（3-5 天）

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
