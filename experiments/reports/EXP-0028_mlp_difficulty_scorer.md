# EXP-0028: MLP Difficulty Scorer

**日期**：2026-04-26

**实验 ID**：EXP-0028

## 目标

实现 Phase 2 MLP difficulty scorer，提升 scorer 能力从线性模型到神经网络。

## 配置

- `configs/mlp_scorer_smoke.json`

## 实现

### 核心模块

- `src/flowcurriculum_r0/scorer/mlp_model.py`
  - `MLPDifficultyScorer` 类
  - 可配置 hidden layers
  - Feature normalization (mean/std)
  - Gradient descent training with L2 regularization
  - Checkpoint save/load with metadata

### 训练脚本

- `scripts/train_mlp_scorer.py`
  - 从 buffer 加载 features 和 labels
  - 训练 MLP scorer
  - 输出 train MSE
  - 保存 checkpoint

### Service 集成

- `LearnedScorerService` 更新
  - 自动检测 model_type (linear/mlp)
  - 统一接口支持两种模型

## 结果

### 训练统计

```
Training samples: 25
Hidden dims: (32, 32)
Epochs: 300
Learning rate: 0.001
L2 regularization: 0.0001

Train MSE: 0.09737
```

### 对比

- Linear scorer (EXP-0003): Train MSE ~0.0767 (18 samples)
- MLP scorer (EXP-0028): Train MSE 0.09737 (25 samples)

## 分析

### 成功点

1. **MLP scorer 可训练**：神经网络模型可成功训练
2. **Feature normalization**：使用 mean/std 标准化特征
3. **Checkpoint 兼容**：与 linear scorer 共享统一接口
4. **Service 自动检测**：LearnedScorerService 可自动识别模型类型

### 局限性

1. **小数据集**：仅 25 个训练样本，容易过拟合
2. **无 train/eval split**：未分离训练集和验证集
3. **特征仍是代理信号**：缺少 pass@K、多采样 entropy
4. **无 ranking loss**：仍是回归任务，未优化排序

## 结论

Phase 2 MLP difficulty scorer 已实现。当前实现验证了神经网络 scorer 的可行性，但在小数据集上效果与线性模型相当。需要更大规模数据和更丰富特征才能体现 MLP 优势。

## 下一步

1. 增加训练数据规模
2. 实现 train/eval split
3. 增加 pass@K 和多采样 entropy 特征
4. 考虑 pairwise ranking loss
5. 超参数调优（hidden dims、learning rate、epochs）
