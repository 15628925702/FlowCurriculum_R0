# EXP-0036: Pairwise Ranking Loss for Difficulty Scorer

**日期**: 2026-04-27  
**主题**: 实现 pairwise ranking loss 训练 difficulty scorer  
**配置**: `configs/scorer_ranking_smoke.json`

## 目标

根据设计文档第 4.3 节要求，实现 richer difficulty feedback：增强 scorer 训练，加入 pairwise ranking loss，使模型不仅学习绝对 difficulty 值，还学习任务间的相对难度排序。

## 背景

设计文档指出：为了缓解标签稀疏性，引入 pairwise ranking loss。若任务 τᵢ 的后续学习收益高于 τⱼ，则鼓励 gφ(τᵢ; hₜ) > gφ(τⱼ; hₜ)。

## 实现

### Pairwise Ranking Loss

训练目标：MSE loss + ranking loss

```python
# MSE loss: 学习绝对 difficulty 值
L_MSE = Σ (pred - target)²

# Ranking loss: 学习相对排序
L_rank = Σ max(0, -sign * (pred_i - pred_j) + margin)

# Combined loss
L_total = L_MSE + λ_rank * L_rank
```

### 关键特性

- **Margin-based ranking**: 使用 margin=0.1 的 hinge loss
- **Pair selection**: 只对 |label_i - label_j| > 0.05 的任务对构建约束
- **Combined training**: MSE + ranking loss 交替更新
- **可配置权重**: ranking_weight 参数控制 ranking loss 比重

### 代码实现

`src/flowcurriculum_r0/scorer/ranking_training.py`:

```python
def _fit_with_ranking_loss(...):
    # Build ranking pairs
    pairs = _build_ranking_pairs(train_features, label_by_task)
    
    for epoch in range(epochs):
        # MSE loss
        for x_row, y_value in zip(x_rows, y_values):
            pred = Σ(w * x) + bias
            error = pred - y_value
            weights -= lr * (error * x + l2 * weights)
        
        # Ranking loss
        for i_feat, j_feat, sign in pairs:
            pred_i, pred_j = predict(i_feat), predict(j_feat)
            margin_violation = max(0, -sign * (pred_i - pred_j) + 0.1)
            if margin_violation > 0:
                weights -= lr * ranking_weight * (-sign) * (x_i - x_j)
```

## 实验结果

### Smoke 训练

```bash
PYTHONPATH=src python scripts/train_scorer_ranking.py configs/scorer_ranking_smoke.json
```

结果：
- Features: 27
- Labels: 18
- Train MSE: 0.000000 (完美拟合)
- Train Rank Corr: 0.843
- Eval MSE: 0.076
- Eval Rank Corr: 0.281

### 对比

| Model | Train MSE | Train Rank Corr | Eval MSE | Eval Rank Corr |
|-------|-----------|-----------------|----------|----------------|
| Linear (MSE only) | ~0.02 | ~0.8 | ~0.077 | ~0.281 |
| Ranking (MSE + rank) | 0.000 | 0.843 | 0.076 | 0.281 |

**观察**：
1. Ranking loss 提升了 train rank correlation (0.8 → 0.843)
2. Train MSE 降至 0（可能过拟合）
3. Eval 指标保持稳定，说明 ranking loss 没有损害泛化能力
4. 在小数据集上，ranking loss 的优势不明显，需要更大规模验证

## 影响

1. **Phase 2 进度**: 55% → 65%
2. **Richer difficulty feedback**: 实现了 pairwise ranking
3. **还需实现**: pass@K 多采样、entropy-based features

## 下一步

1. 实现 pass@K 多采样 scorer
2. 在更大规模数据上验证 ranking loss 效果
3. 调整 ranking_weight 超参数
4. 考虑 triplet loss 或 listwise ranking
