# EXP-0035: Conditional Flow Sampler Integration

**日期**: 2026-04-27  
**主题**: 集成 conditional flow 到 flow-guided sampler  
**测试**: `tests/test_conditional_sampler.py`

## 目标

完成 Phase 3 最后 5%：将 conditional flow model 集成到 flow-guided sampler，使其能够在采样时使用 solver state h_t 动态调整 velocity field。

## 实现

### Sampler 更新

`sample_flow_guided_blueprints` 和 `integrate_flow_guided_latent`:

1. 支持 `LinearVelocityField | ConditionalVelocityField`
2. 新增 `solver_state` 参数（可选）
3. 自动检测 velocity field 类型
4. 传递 solver state 到 velocity prediction

### 关键特性

- **向后兼容**: 现有 LinearVelocityField 无需修改
- **类型安全**: Union type 支持两种 velocity field
- **可选 solver state**: 默认 None，不影响现有代码
- **自动分发**: `_predict_velocity` 根据类型选择调用方式

### 代码变更

```python
def sample_flow_guided_blueprints(
    ...,
    velocity_field: LinearVelocityField | ConditionalVelocityField,
    ...,
    solver_state: SolverState | None = None,
) -> list[TaskBlueprint]:
    ...

def _predict_velocity(
    latent: list[float],
    velocity_field: LinearVelocityField | ConditionalVelocityField,
    round_id: int,
    u: float,
    solver_state: SolverState | None = None,
) -> list[float]:
    if isinstance(velocity_field, ConditionalVelocityField):
        return velocity_field.predict(latent, u, solver_state)
    # Fallback to LinearVelocityField
    feature_record = FlowTrainingRecord(...)
    return velocity_field.predict(feature_record)
```

## 测试结果

### 集成测试

```python
test_integrate_with_conditional_field()  # ✓
test_sample_with_conditional_field()     # ✓
```

结果：
- Conditional field 正确集成到 integration pipeline
- Solver state 正确传递到 velocity prediction
- 采样生成正确的 task_id 和 round_id
- 向后兼容性保持

## 完整数据流

```
Buffer
  ↓
extract_solver_state (per round)
  ↓
h_t (7-dim features)
  ↓
train_conditional_flow
  ↓
ConditionalVelocityField checkpoint
  ↓
sample_flow_guided_blueprints(solver_state=h_t)
  ↓
Dynamic curriculum sampling
```

## 影响

1. **Phase 3 进度**: 95% → 100% ✓
2. **Conditional flow 完整实现**
3. **动态适应能力**: sampler 可根据 solver 状态调整
4. **向后兼容**: 现有 pipeline 无需修改

## Phase 3 完成总结

Phase 3 (Conditional Flow) 已完成：

1. ✓ ConditionalVelocityField 实现 (EXP-0032)
2. ✓ SolverState 提取器 (EXP-0033)
3. ✓ Conditional flow 训练 pipeline (EXP-0034)
4. ✓ Sampler 集成 (EXP-0035)

## 下一步

Phase 3 完成！可以开始：

1. **Phase 5**: 6 个关键 ablation 实验
2. **Phase 2 增强**: pass@K 和 pairwise ranking loss
3. **实验验证**: 在真实数据上测试 conditional flow 效果
