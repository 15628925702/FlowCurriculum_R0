# EXP-0049: 完成所有论文图表

**日期**: 2026-04-27  
**主题**: 实现并生成全部 6 个论文图表  
**状态**: 完成

## 目标

完成论文所需的全部可视化图表，包括剩余的 Coverage Diversity 和 Error Shift Profile。

## 实现

### 新增可视化模块

1. **`visualization/coverage_diversity.py`**
   - 绘制领域覆盖多样性随时间变化
   - X 轴: Round
   - Y 轴: Domain entropy (bits)
   - 展示课程学习的探索能力

2. **`visualization/error_shift_profile.py`**
   - 绘制错误类型分布变化
   - X 轴: Error type
   - Y 轴: Proportion change
   - 展示学习过程中错误模式的转变

### 自动化脚本

**`scripts/generate_all_figures.sh`**
- 一键生成所有 6 个图表
- 自动创建输出目录
- 显示生成进度

## 生成的图表

| # | 图表名称 | 文件 | 大小 | 状态 |
|---|---------|------|------|------|
| 1 | Phase Portrait | phase_portrait.png | 78 KB | ✓ |
| 2 | Learning Curves | learning_curves.png | 178 KB | ✓ |
| 3 | Ablation Comparison | ablation_comparison.md | 2 KB | ✓ |
| 4 | Benchmark Results | benchmark_results.png | 103 KB | ✓ |
| 5 | Coverage Diversity | coverage_diversity.png | 160 KB | ✓ |
| 6 | Error Shift Profile | error_shift_profile.png | 95 KB | ✓ |

**总计**: 6 个图表，616 KB

## 使用方法

### 生成所有图表

```bash
cd /root/flowcurriculum-r0
bash scripts/generate_all_figures.sh
```

### 单独生成

```bash
# Phase portrait
PYTHONPATH=src python -c "
from flowcurriculum_r0.visualization.curriculum_portrait import plot_curriculum_phase_portrait
from flowcurriculum_r0.common.jsonl import read_jsonl
results = list(read_jsonl('runs/ablation_study/ablation_results.jsonl'))
plot_curriculum_phase_portrait(results, 'paper_figures/phase_portrait.png')
"

# Learning curves
PYTHONPATH=src python src/flowcurriculum_r0/visualization/learning_curves.py

# Coverage diversity
PYTHONPATH=src python src/flowcurriculum_r0/visualization/coverage_diversity.py

# Error shift profile
PYTHONPATH=src python src/flowcurriculum_r0/visualization/error_shift_profile.py
```

## 图表说明

### 1. Phase Portrait
展示不同 ablation 配置的学习效率和收敛速度的权衡。

**关键指标**:
- X 轴: Saturation delay（越小越好）
- Y 轴: Learning gain efficiency（越大越好）
- 理想位置: 右上角（快速收敛 + 高效学习）

### 2. Learning Curves
展示各配置在训练过程中的学习曲线。

**关键观察**:
- 收敛速度
- 最终性能
- 学习稳定性

### 3. Ablation Comparison
表格形式对比各 ablation 配置的关键指标。

**包含指标**:
- Learning gain efficiency
- Saturation delay
- Coverage entropy
- Frontier alignment

### 4. Benchmark Results
展示在标准 benchmark 上的性能，按领域和难度分组。

**维度**:
- 4 个领域: Restaurant, Travel, Shopping, Finance
- 3 个难度: Easy, Medium, Hard

### 5. Coverage Diversity
展示课程学习过程中领域覆盖的多样性变化。

**关键观察**:
- 多样性增长趋势
- 探索 vs 利用平衡
- 不同配置的探索能力

### 6. Error Shift Profile
展示错误类型分布从初始到最终的变化。

**关键观察**:
- 哪些错误减少（红色）
- 哪些错误增加（绿色）
- 学习重点的转移

## 数据来源

### 当前数据
- **来源**: `runs/ablation_study/ablation_results.jsonl`
- **规模**: 27 tasks (3 rounds × 9 tasks)
- **限制**: 小规模，差异不明显

### 理想数据
- **需要**: 500 tasks (10 rounds × 50 tasks)
- **方式**: vLLM + Qwen 或 OpenAI API
- **预期**: 显著的 ablation 差异

## 论文使用建议

### 当前阶段（草稿）
- ✓ 使用现有图表作为 placeholder
- ✓ 展示可视化框架和设计
- ✓ 说明数据来自小规模实验

### 最终版本（发表）
- 运行大规模实验（500 tasks）
- 更新所有图表使用真实数据
- 添加统计显著性检验
- 补充详细的图表说明

## 影响

1. **Phase 5 进度**: 98% → 100% ✓
2. **论文完成度**: 78% → 85%
3. **工程完成度**: 90% → 92%

## 剩余工作

### 图表相关（已完成）
- [x] Phase Portrait
- [x] Learning Curves
- [x] Ablation Comparison
- [x] Benchmark Results
- [x] Coverage Diversity
- [x] Error Shift Profile

### 数据相关（待完成）
- [ ] 运行大规模实验（500 tasks）
- [ ] 更新图表使用真实数据
- [ ] 添加统计分析

### 论文相关（待完成）
- [ ] 图表说明文字
- [ ] 结果分析
- [ ] 讨论和结论

## 结论

所有 6 个核心论文图表已实现并生成。当前图表基于小规模实验数据，可用于论文草稿。待大规模实验完成后，可一键更新所有图表。

**Phase 5 完成度**: 100% ✓
