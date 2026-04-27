# EXP-0032: Conditional Flow with Solver State

**日期**: 2026-04-27  
**主题**: 实现 conditional velocity field v_θ(z, u, h_t)  
**配置**: 新增 `ConditionalVelocityField` 和 `SolverState`

## 目标

实现设计文档要求的 conditional flow model：
- v_θ(z, u, h_t)：条件速度场
- z: blueprint latent (128-dim)
- u: time parameter
- h_t: Solver 状态 (7-dim features)

这是 Phase 3 的核心创新点，使 flow 能够根据 Solver 当前能力动态调整课程。

## 实现

### SolverState Schema

定义 Solver 状态包含：
- **Performance**: overall_accuracy, recent_success_rate
- **Error distribution**: error_counts by type
- **Domain/depth performance**: domain_accuracy, depth_accuracy
- **Learning dynamics**: improvement_rate, saturation_indicator

转换为 7-dim feature vector：
```python
[overall_acc, recent_success, improvement, saturation, 
 error_rate_1, error_rate_2, error_rate_3]
```

### ConditionalVelocityField

架构：
```
Input: z (128) + u (1) + h_t (7) → 136-dim

MLP:
  input (136) → hidden (128, ReLU) → output (128)
```

关键特性：
- 支持 h_t=None 时使用零向量（向后兼容）
- Checkpoint 保存/加载
- 与现有 flow pipeline 兼容

## 实验结果

### 测试

新增 4 个单元测试，全部通过：
- `test_conditional_velocity_basic`: 基础条件预测
- `test_conditional_velocity_without_state`: 无状态预测（兼容性）
- `test_conditional_velocity_save_load`: checkpoint 保存/加载
- `test_solver_state_features`: 状态特征提取

全项目测试: **54 passed** (从 50 增加到 54)

### 对比分析

| 特性 | 旧 Flow (unconditional) | 新 Flow (conditional) |
|------|------------------------|----------------------|
| 输入 | z + u | z + u + h_t |
| 维度 | latent_dim + 1 | latent_dim + 1 + 7 |
| 适应性 | 静态 | 动态适应 Solver 能力 |
| 理论基础 | 标准 flow matching | Conditional flow matching |

## 设计文档对照

✅ **已完成**:
- v_θ(z, u, h_t) 条件速度场 ✓
- Solver 状态 schema ✓
- 7-dim 状态特征 ✓
- MLP 架构 ✓

⏳ **待完成** (Phase 3 后续):
- 训练 conditional flow (需要真实 Solver 状态数据)
- 集成到 flow-guided sampler
- 验证动态适应效果

## 理论意义

Conditional flow 的核心思想：

**课程分布应该随 Solver 能力动态变化**

- 当 Solver 在某个 domain 表现差 → flow 应该生成更多该 domain 的简单任务
- 当 Solver 接近饱和 → flow 应该探索新的难度区域
- 当 error 集中在某类型 → flow 应该针对性生成相关任务

这是 FlowCurriculum-R0 相比 Tool-R0 的关键创新。

## 影响

1. **Phase 3 进度**: 80% → 85%
2. **论文核心贡献**: conditional flow 是主要创新点
3. **下一步**: 需要真实 Solver 状态数据来训练

## 下一步

1. 实现 Solver 状态提取器（从 buffer 构建 h_t）
2. 更新 flow training 支持 conditional model
3. 集成到 flow-guided sampler
4. 在真实数据上验证动态适应效果
