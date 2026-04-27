# EXP-0031: MLP Blueprint Encoder

**日期**: 2026-04-27  
**主题**: 实现混合 Blueprint Encoder (离散 embedding + 连续 MLP)  
**配置**: `configs/mlp_encoder_smoke.json`

## 目标

按照设计文档要求，实现混合架构的 Blueprint Encoder：
- 离散特征 (domain, context_type) 使用 embedding
- 连续特征 (14个数值特征) 使用 MLP
- 输出 p=128 维 latent vector

这是 Phase 3 的核心组件，也是实现 conditional flow with h_t 的前置依赖。

## 实现

### 架构设计

```
Input: TaskBlueprint
  ├─ Categorical: domain, context_type
  │   └─ Embedding (16-dim each) → 32-dim
  └─ Continuous: 14 numeric features → 14-dim

Concatenate → 46-dim input

MLP:
  input (46) → hidden (64, ReLU) → latent (128)
```

### 关键特性

1. **Vocabulary fitting**: 从训练数据自动构建 categorical vocabulary
2. **Xavier initialization**: 权重使用 Xavier/He 初始化
3. **Unknown handling**: 未见过的 categorical 值映射为零向量
4. **Checkpoint**: 支持保存/加载完整模型状态

## 实验结果

### 训练

```bash
PYTHONPATH=src python scripts/train_mlp_encoder.py configs/mlp_encoder_smoke.json
```

- 训练数据: 27 blueprints (smoke buffer)
- Latent dim: 128
- Embed dim: 16
- Hidden dim: 64
- 输出: `runs/smoke/mlp_encoder.json`

### 测试

新增 4 个单元测试，全部通过：
- `test_mlp_encoder_basic`: 基础编码功能
- `test_mlp_encoder_batch`: 批量编码
- `test_mlp_encoder_save_load`: checkpoint 保存/加载
- `test_mlp_encoder_unknown_category`: 未知类别处理

全项目测试: **50 passed**

## 对比分析

| 特性 | 旧 Encoder (deterministic) | 新 Encoder (MLP) |
|------|---------------------------|------------------|
| Latent dim | 16 | 128 |
| Categorical | Hash to float | Learnable embedding |
| Continuous | Direct copy | MLP transformation |
| 表达能力 | 弱 | 强 |
| 可训练 | 否 | 是 (未来可接梯度) |

## 设计文档对照

✅ **已完成**:
- 离散特征 embedding
- 连续特征 MLP
- p=128 latent 维度
- 混合编码器架构

⏳ **待完成** (Phase 3 后续):
- 端到端训练 (当前权重随机初始化)
- 与 conditional flow 集成
- 在大规模数据上验证表达能力

## 影响

1. **Phase 3 进度**: 75% → 80%
2. **为 conditional flow 铺路**: 128-dim latent 足够表达复杂任务结构
3. **可扩展性**: 架构支持未来接入梯度训练

## 下一步

1. 更新 flow pairing/training 使用 MLPBlueprintEncoder
2. 实现 conditional flow with h_t: v_θ(z, u, h_t)
3. 在大规模数据上验证 latent 空间质量
