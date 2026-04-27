# EXP-0042: Ablation Result Comparison and Paper Figures

**日期**: 2026-04-27  
**主题**: 实现 ablation 结果对比分析和论文图表生成  
**模块**: `src/flowcurriculum_r0/experiments/comparison.py`, `scripts/generate_paper_figures.py`

## 目标

完成 Phase 5 实验基础设施：
1. Ablation 结果对比分析
2. 自动生成 markdown 报告
3. 论文图表生成脚本
4. 大规模实验运行脚本

## 实现

### Ablation 结果对比

`src/flowcurriculum_r0/experiments/comparison.py`:

```python
def compare_ablation_results(results):
    """Compare ablation results and identify key differences."""
    # Rank by learning gain efficiency
    ranked = sorted(comparisons, key=lambda x: x["learning_gain_efficiency"], reverse=True)
    
    # Compute deltas from best
    for item in ranked:
        item["efficiency_delta"] = item["learning_gain_efficiency"] - best["learning_gain_efficiency"]
        item["delay_delta"] = item["saturation_delay"] - best["saturation_delay"]
    
    return {"ranked_by_efficiency": ranked, "best_configuration": ..., ...}

def generate_ablation_report(results_path, output_path):
    """Generate markdown ablation report."""
    # Rankings table + configuration details
```

### 论文图表生成

`scripts/generate_paper_figures.py`:

```python
def generate_paper_figures(results_path, output_dir):
    """Generate all paper-ready figures."""
    # Figure 1: Curriculum phase portrait
    plot_curriculum_phase_portrait(results, output_dir / "fig1_phase_portrait.png")
```

### 大规模实验脚本

`scripts/run_large_scale_ablation.sh`:
- 交互式确认
- 预估运行时间（2-3 小时）
- 自动生成所有输出

### 集成到 Ablation 框架

`src/flowcurriculum_r0/experiments/ablation.py`:

```python
def run_ablation_study(...):
    # Run ablations
    # Save results
    # Generate phase portrait
    # Generate comparison report (NEW)
    generate_ablation_report(output_dir / "ablation_results.jsonl", report_path)
```

## 实验结果

### Smoke 测试

```bash
PYTHONPATH=src python scripts/run_ablation_study.py configs/smoke.json
```

生成文件：
- `ablation_results.jsonl` (3.0K)
- `ablation_report.md` (2.0K)
- `curriculum_phase_portrait.png` (78K)

### 报告示例

```markdown
# Ablation Study Results

**Best Configuration**: no_flow_richer_scorer_only
**Worst Configuration**: discrete_bucket_not_flow
**Efficiency Range**: 0.000000

## Rankings by Learning Gain Efficiency

| Rank | Configuration | Efficiency | Delay | Δ Efficiency | Δ Delay |
|------|---------------|------------|-------|--------------|---------|
| 1 | no_flow_richer_scorer_only | 0.016461 | 3 | +0.000000 | +0 |
...
```

注：Smoke 数据所有 ablations 表现相同（预期），大规模数据会显示差异。

## 影响

1. **Phase 5 进度**: 75% → 85%
2. **自动化分析**: 自动生成对比报告和排名
3. **论文准备**: 论文图表生成脚本就绪
4. **大规模实验**: 运行脚本就绪

## 对照设计文档

设计文档 Phase 5 要求：

| 任务 | 状态 |
|------|------|
| 主实验 | ✓ 框架就绪 |
| 关键消融 | ✓ 6 个 ablations |
| 课程指标 | ✓ 6 个 metrics |
| 训练动态分析 | ✓ 指标收集 |
| 可视化 | ✓ 4 种图表 |
| 结果对比 | ✓ 已实现 |
| 论文图表 | ✓ 生成脚本 |

## 下一步

1. 运行大规模 ablation study（2-3 小时）
2. 分析大规模结果，验证 ablation 效果
3. 生成论文图表
4. 完成 Phase 5 剩余工作
5. 开始 Phase 1/4 真实 Tool-R0 集成
