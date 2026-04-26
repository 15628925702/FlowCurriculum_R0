# EXP-0025 MLP Velocity Field

## 日期

2026-04-26

## 目标

实现 MLP velocity field，从 linear baseline 升级到 neural flow model。

## 完成内容

- 实现 `MLPVelocityField` class
- 实现 `train_mlp_flow` 函数（numpy-based gradient descent）
- 增加 `scripts/train_mlp_flow.py`
- 增加 `configs/mlp_flow_smoke.json`
- 使用 diverse_large 训练数据（108 records）

## 运行命令

```bash
pytest -q
PYTHONPATH=src python scripts/train_mlp_flow.py --config configs/mlp_flow_smoke.json
```

## 结果

**MLP flow (hidden_dims=[64, 64], epochs=500, lr=0.001, l2=0.01):**
- Train MSE: 2.78
- Eval MSE: 3.98
- All MSE: 3.02

**对比 Linear flow (diversity_aware pairing):**
- Train MSE: 4.38
- Eval MSE: 1.41
- All MSE: 3.83

## 解读

1. **Training improvement**:
   - MLP train MSE 2.78 vs Linear 4.38，改善 36%
   - MLP all MSE 3.02 vs Linear 3.83，改善 21%
   - 说明 MLP 有更强的拟合能力

2. **Overfitting observed**:
   - MLP eval MSE 3.98 vs Linear 1.41，退化 182%
   - Train/eval gap: MLP 1.20 vs Linear 3.10
   - MLP 在小数据集（108 records）上过拟合

3. **原因分析**:
   - 数据量不足：108 records 对于 64x64 MLP 太少
   - 正则化不够：l2=0.01 可能不足以防止过拟合
   - 网络容量过大：64x64 对于 16D latent 可能过大

## 下一步

- 减小网络容量（如 32x32 或 16x16）
- 增加正则化（更大的 l2 或 dropout）
- 使用更大规模训练数据
- 考虑 early stopping

## 限制

- 当前是 numpy-based 实现，不是 PyTorch
- 没有 batch training，是 full-batch gradient descent
- 没有 learning rate schedule
- 没有 early stopping
- 没有 conditional on h_t（Solver state）

## 意义

这是从 linear baseline 到 neural flow 的第一步，验证了 MLP velocity field 的可行性。虽然在小数据集上过拟合，但证明了架构可以工作。
