# 2026-04-26 Phase 3 OT Pairing

## 本次目标

实现 Optimal Transport (OT) pairing，替代 greedy diversity-aware pairing，实现全局最优配对。

## 当前问题

当前 diversity-aware pairing 虽然改善了 96%，但仍未完全解决 coverage entropy drop：
- diversity-aware pairing + matching: coverage entropy delta -0.042
- 仍是 greedy matching，不是全局最优
- 可能存在更优的全局配对方案

## OT Pairing 设计

### 核心思路

使用 Optimal Transport 在 source pool 和 frontier pool 之间做全局最优配对：
- 构造 cost matrix：`C[i,j] = euclidean_distance(source[i], frontier[j])`
- 求解 OT 问题：最小化总传输成本
- 保证每个 frontier 最多被匹配一次

### 实现方案

**方案 1：使用 POT 库**
- 引入 `POT` (Python Optimal Transport) 依赖
- 使用 `ot.emd` (Exact EMD) 或 `ot.sinkhorn` (Entropy-regularized OT)
- 优点：成熟库，理论保证
- 缺点：新依赖，可能 overkill

**方案 2：使用 scipy.optimize.linear_sum_assignment**
- 使用 scipy 内置的 Hungarian algorithm
- 适用于 balanced assignment problem
- 优点：无新依赖，scipy 已在 pyproject.toml
- 缺点：只支持 balanced case（source count = frontier count）

**方案 3：简化 OT with scipy**
- 当 source count != frontier count 时，padding 虚拟节点
- 虚拟节点的 cost 设为较大值（如 max_cost * 2）
- 使用 scipy.optimize.linear_sum_assignment 求解
- 优点：无新依赖，支持 unbalanced case
- 缺点：需要 padding 逻辑

### 当前选择

先实现方案 3（简化 OT with scipy），原因：
1. 不引入新依赖
2. scipy 已在项目中
3. 支持 unbalanced case
4. 计算复杂度 O(n^3)，对 smoke-level 数据可接受

如果后续需要更高级的 OT 功能（entropy regularization、partial OT），再考虑引入 POT。

## 完成内容

- 实现 `ot_pairing` 函数
- 使用 `scipy.optimize.linear_sum_assignment` (Hungarian algorithm)
- 支持 unbalanced case（padding 虚拟节点）
- 在 `flow/data_export.py` 支持 `pairing_strategy=ot`
- 增加单元测试 `test_flow_ot_pairing.py`
- 增加配置 `configs/diverse_training_pipeline_ot.json`
- 增加配置 `configs/flow_eval_protocol_ot.json`
- 训练 OT flow checkpoint
- 运行 protocol 验证效果
- 增加 EXP-0021 实验报告

## 验证

```bash
pytest -q
PYTHONPATH=src python scripts/train_diverse_pipeline.py --config configs/diverse_training_pipeline_ot.json
PYTHONPATH=src python scripts/eval_flow_protocol.py --config configs/flow_eval_protocol_ot.json
```

结果：

- `pytest -q`：43 passed
- OT pairing 产生 8 条 latent pairs，mean cost 约 4.84
- 每个 frontier 只被匹配一次（unique frontiers = 8）
- OT flow checkpoint 训练完成，all MSE 约 1.66
- Protocol 对比显示：
  - nearest pairing + greedy matching: coverage entropy delta -1.082
  - diversity-aware pairing + diversity-aware matching: coverage entropy delta -0.042
  - OT pairing + greedy matching: coverage entropy delta -1.082
  - OT pairing + diversity-aware matching: coverage entropy delta -0.042

## 解读

1. **OT pairing 实现正确**：使用 scipy Hungarian algorithm 求解全局最优配对，支持 unbalanced case
2. **Matching strategy 是关键瓶颈**：无论 pairing 用什么策略，matching 阶段的 diversity-aware 才是决定性因素
3. **OT pairing 的价值**：在当前 smoke 规模下与 diversity-aware greedy 效果相同，但提供理论上的全局最优保证
4. **当前方法的优势**：无新依赖、计算复杂度可控、理论保证全局最优

## 下一步

- 在更大规模场景下验证 OT 优势
- 考虑在 matching 阶段也使用 OT
- 考虑 entropy-regularized OT 或 partial OT
- 增加更多 diversity 维度（menu size、constraint count 等）

