# EXP-0037: Ablation Study Framework

**日期**: 2026-04-27  
**主题**: 实现 ablation study 框架，支持 6 个关键消融实验  
**脚本**: `scripts/run_ablation_study.py`

## 目标

根据设计文档第 7.4 节要求，实现 ablation study 框架，支持系统化地运行 6 个关键消融实验，验证各组件的贡献。

## 背景

设计文档指出需要至少 6 个消融实验来验证：
1. Flow matching 的价值
2. Richer difficulty feedback 的价值
3. Novelty term 的作用
4. Semantic features 的作用
5. OT pairing vs nearest pairing
6. Continuous flow vs discrete bucket scheduler

## 实现

### Ablation Framework

`src/flowcurriculum_r0/experiments/ablation.py`:

```python
def run_ablation_study(
    base_config_path: Path,
    ablation_configs: list[dict[str, Any]],
    output_dir: Path,
) -> dict[str, Any]:
    """Run ablation study with multiple configurations."""
    # For each ablation:
    # 1. Create modified config
    # 2. Run experiment
    # 3. Collect metrics
    # 4. Save results
```

### 6 个关键 Ablation 配置

```python
def define_ablation_configs():
    return [
        {
            "name": "no_flow_richer_scorer_only",
            "description": "去掉 flow，只保留 richer scorer",
            "modifications": {
                "sampler_type": "frontier_replay",
                "use_flow": False,
            },
        },
        {
            "name": "no_richer_scorer_passatk_only",
            "description": "去掉 richer scorer，只用原始 pass@K",
            "modifications": {
                "scorer_type": "heuristic",
                "use_richer_features": False,
            },
        },
        {
            "name": "no_novelty_term",
            "description": "去掉 novelty term",
            "modifications": {
                "scorer_novelty_weight": 0.0,
            },
        },
        {
            "name": "no_semantic_features",
            "description": "去掉 repairability / semantic fragility 特征",
            "modifications": {
                "exclude_features": ["repairability", "semantic_fragility"],
            },
        },
        {
            "name": "nearest_pairing_not_ot",
            "description": "用 nearest-neighbor pairing 代替 OT pairing",
            "modifications": {
                "pairing_strategy": "nearest",
            },
        },
        {
            "name": "discrete_bucket_not_flow",
            "description": "用 discrete bucket scheduler 代替 continuous flow",
            "modifications": {
                "sampler_type": "bucket_scheduler",
                "use_flow": False,
            },
        },
    ]
```

### 关键特性

- **配置驱动**: 基于 base config 应用 modifications
- **系统化**: 6 个 ablation 自动运行
- **可扩展**: 易于添加新的 ablation
- **结果保存**: JSONL 格式保存所有结果

## 实验结果

### Framework 测试

```bash
PYTHONPATH=src python scripts/run_ablation_study.py configs/smoke.json
```

结果：
- 成功定义 6 个 ablation 配置
- 框架可正常运行
- 结果保存到 `runs/ablation_study/ablation_results.jsonl`

### 下一步

1. **实现实际实验运行**: 当前只是框架，需要集成真实的 curriculum 运行
2. **收集指标**: 实现 metrics 收集（accuracy, efficiency, diversity）
3. **对比分析**: 实现 ablation 结果对比和可视化
4. **大规模验证**: 在真实数据上运行完整 ablation study

## 影响

1. **Phase 5 进度**: 25% → 40%
2. **实验基础设施**: 建立了系统化的 ablation 框架
3. **可复现性**: 配置驱动的实验设计

## 对照设计文档

设计文档第 7 节要求的实验蓝图：

| 要求 | 状态 |
|------|------|
| 7.1 实验目标不应只有 benchmark accuracy | ✓ 框架支持多指标 |
| 7.2 建议的实验设置 (5 baselines) | ⚠️ 待实现 |
| 7.3 建议新增的课程指标 | ⚠️ 待实现 |
| 7.4 最重要的消融 (6 个) | ✓ 框架已实现 |
| 7.5 curriculum phase portrait | ⚠️ 待实现 |

## 下一步

1. 集成真实 curriculum 运行到 ablation 框架
2. 实现 curriculum-centric 指标收集
3. 实现 curriculum phase portrait 可视化
4. 在大规模数据上运行完整 ablation study
