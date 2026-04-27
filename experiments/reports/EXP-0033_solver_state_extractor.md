# EXP-0033: Solver State Extractor

**日期**: 2026-04-27  
**主题**: 实现 Solver 状态提取器，从 buffer 构建 h_t  
**配置**: 新增 `extract_solver_state` 函数

## 目标

实现从 task buffer 提取 Solver 状态的功能，为 conditional flow 提供 h_t 输入。

## 实现

### 功能

`extract_solver_state(buffer, round_id, solver_id, lookback_rounds)` 从 buffer 提取：

1. **Performance metrics**
   - overall_accuracy: 当前轮准确率
   - recent_success_rate: 最近 N 轮成功率

2. **Error distribution**
   - error_counts: 按错误类型统计

3. **Domain/depth performance**
   - domain_accuracy: 各 domain 准确率
   - depth_accuracy: 各 call_depth 准确率

4. **Learning dynamics**
   - improvement_rate: 相比上一轮的提升
   - saturation_indicator: 饱和度指标 (high acc + low improvement)

### 关键特性

- 支持多轮回溯 (lookback_rounds)
- 自动处理空数据情况
- 输出标准 SolverState schema

## 实验结果

### 测试

新增 3 个单元测试，全部通过：
- `test_extract_solver_state_basic`: 基础提取
- `test_extract_solver_state_multi_round`: 多轮提取和 improvement 计算
- `test_extract_solver_state_empty`: 空数据处理

全项目测试: **57 passed** (从 54 增加到 57)

### 示例输出

```python
SolverState(
    solver_id='solver-v0',
    round_id=2,
    overall_accuracy=0.75,
    recent_success_rate=0.625,
    error_counts={'grounding': 2, 'none': 6},
    domain_accuracy={'travel': 0.8, 'calendar': 0.7},
    depth_accuracy={'1': 0.9, '2': 0.6},
    improvement_rate=0.25,  # 0.75 - 0.50
    saturation_indicator=0.19  # 0.75 * (1 - 0.25)
)
```

## 集成路径

Solver 状态提取器完成了 conditional flow 的数据准备：

```
Buffer → extract_solver_state → h_t → ConditionalVelocityField
```

下一步：
1. 更新 flow training 支持 h_t
2. 在 flow-guided sampler 中使用 h_t
3. 验证动态适应效果

## 影响

1. **Phase 3 进度**: 85% → 88%
2. **完成 conditional flow 数据链路**
3. **为训练和集成铺路**

## 下一步

1. 更新 flow training records 包含 h_t
2. 训练 conditional flow model
3. 集成到 flow-guided sampler
4. 实验验证动态适应效果
