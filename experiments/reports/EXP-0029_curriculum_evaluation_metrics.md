# EXP-0029: Curriculum Evaluation Metrics

**日期**：2026-04-26

**实验 ID**：EXP-0029

## 目标

实现 Phase 5 curriculum evaluation，提供综合指标评估 curriculum 效果。

## 配置

无独立配置文件，直接对 buffer 进行评估。

## 实现

### 核心脚本

- `scripts/evaluate_curriculum.py`
  - 从 buffer 加载 tasks、executions、blueprints
  - 计算 overall metrics
  - 计算 per-round metrics
  - 计算 per-source metrics (baseline vs flow_guided)
  - 计算 learning curve (cumulative success rate)
  - 输出 curriculum_evaluation.json

## 结果

### Overall Metrics

```json
{
  "total_tasks": 40,
  "total_executions": 40,
  "success_count": 34,
  "success_rate": 0.85,
  "domain_count": 3,
  "domain_distribution": {
    "travel": 18,
    "finance": 13,
    "calendar": 9
  },
  "avg_call_depth": 0.9,
  "avg_menu_size": 3.0
}
```

### Learning Curve

| Round | Cumulative Tasks | Success Rate |
|-------|------------------|--------------|
| 1     | 10               | 0.60         |
| 2     | 25               | 0.76         |
| 3     | 40               | 0.85         |

**Improvement**: 0.60 → 0.85 (+42%)

### Source Comparison

| Source       | Tasks | Success Rate |
|--------------|-------|--------------|
| baseline     | 30    | 0.80         |
| flow_guided  | 10    | 1.00         |

**Flow-guided advantage**: +20% success rate

## 分析

### 成功点

1. **Learning curve 可见**：success rate 从 0.60 提升到 0.85
2. **Flow-guided 优势明显**：100% success rate vs baseline 80%
3. **Domain coverage 均衡**：3 个 domains 都有覆盖
4. **Per-round 改善**：Round 3 达到 100% success rate

### 局限性

1. **小规模数据**：仅 40 tasks，统计显著性不足
2. **无 baseline 对比**：缺少 random sampling 或 frontier replay 对照组
3. **无 learning gain 计算**：未量化 curriculum 对 Solver 能力提升的贡献
4. **无 saturation delay**：未评估 curriculum 是否延缓 Solver 饱和
5. **无 efficiency metrics**：未计算 sample efficiency 或 time-to-threshold

## 结论

Phase 5 curriculum evaluation 的第一版已实现。当前实现提供了基础的 success rate、domain coverage 和 learning curve 指标，可初步评估 curriculum 效果。但距离论文级 benchmark、消融实验和相图分析还有距离。

## 下一步

1. 增加 baseline 对照组（random sampling、frontier replay）
2. 计算 learning gain 和 sample efficiency
3. 实现消融实验（ablation study）
4. 增加 saturation delay 和 time-to-threshold 指标
5. 可视化 learning curve 和 phase portrait
