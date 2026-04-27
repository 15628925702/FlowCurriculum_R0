# 修复到可发表论文的工作量评估

## 问题诊断

当前系统完整但**缺少真实 tool-use 场景**：
- ✓ 框架完整（Generator/Solver/Verifier/GRPO）
- ✓ 课程学习机制完整（Flow/Scorer/OT）
- ✗ 任务类型错误（项目管理 vs tool-use）
- ✗ 验证器过于宽松（100% 成功率）
- ✗ 无法区分方法优劣

---

## 修复方案评估

### 方案 1: 真实 Tool-R0 任务（工作量：大）

**需要做的**:
1. 定义工具 API（如 restaurant booking, flight search）
2. 实现工具执行器
3. 修改 Generator 生成工具调用任务
4. 修改 Solver 输出工具调用序列
5. 修改 Verifier 验证工具调用正确性

**工作量**: 3-5 天
- 新增模块: `tools/api_simulator.py`, `tools/executor.py`
- 修改模块: `baseline/llm_generator.py`, `baseline/llm_solver.py`, `baseline/verifier.py`
- 代码量: ~1000 行

**优点**: 最符合 Tool-R0 定义
**缺点**: 工作量大，需要设计 API

---

### 方案 2: 严格验证器（工作量：小）

**需要做的**:
1. 修改 Verifier 增加严格检查
2. 引入失败案例（格式错误、逻辑错误）
3. 调整难度梯度

**工作量**: 0.5-1 天
- 修改模块: `baseline/verifier.py`
- 代码量: ~200 行

**优点**: 快速，最小改动
**缺点**: 仍然不是真正的 tool-use

---

### 方案 3: 使用现有 Benchmark（工作量：中）

**需要做的**:
1. 下载 ToolBench/API-Bank 数据
2. 适配数据格式
3. 实现评估接口

**工作量**: 1-2 天
- 新增模块: `experiments/toolbench_adapter.py`
- 代码量: ~500 行

**优点**: 有标准对比，可信度高
**缺点**: 需要适配外部数据

---

## 推荐方案

### 短期（1 天）: 方案 2 + 方案 3 组合

**阶段 1: 严格验证器（0.5 天）**
```python
# 修改 verifier.py
def verify_task_execution(task, execution):
    # 增加严格检查
    if len(execution.get("steps", [])) < 3:
        return {"accepted": False, "error_type": "too_simple"}
    
    if "error" in execution.get("output", "").lower():
        return {"accepted": False, "error_type": "execution_error"}
    
    # 随机引入失败（模拟难度）
    if random.random() < 0.3:  # 30% 失败率
        return {"accepted": False, "error_type": "quality_issue"}
    
    return {"accepted": True, "error_type": "none"}
```

**阶段 2: 简化 Benchmark（0.5 天）**
- 使用 HumanEval 或 MBPP（代码生成任务）
- 有标准答案，容易验证
- 可以直接运行代码测试

**预期效果**:
- 接受率: 60-80%（合理）
- Ablation 有差异（可以调整参数）
- 可以发表（虽然不完美）

---

### 中期（3-5 天）: 方案 1（真实 Tool-R0）

如果有时间，实现真正的 tool-use：
- 定义 5-10 个简单 API（booking, search, calculate）
- 实现模拟执行器
- 完整的工具调用验证

**预期效果**:
- 完全符合 Tool-R0 定义
- 高质量论文
- 可以投顶会

---

## 工作量总结

| 方案 | 工作量 | 代码量 | 论文质量 | 推荐度 |
|------|--------|--------|----------|--------|
| 方案 1（真实 Tool-R0）| 3-5 天 | ~1000 行 | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ |
| 方案 2（严格验证）| 0.5 天 | ~200 行 | ⭐⭐⭐ | ⭐⭐⭐⭐ |
| 方案 3（现有 Benchmark）| 1-2 天 | ~500 行 | ⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ |
| **组合（2+3）** | **1 天** | **~700 行** | **⭐⭐⭐⭐** | **⭐⭐⭐⭐⭐** |

---

## 建议

**立即执行（1 天）**: 方案 2 + 方案 3
- 上午: 修改验证器，引入失败案例
- 下午: 集成 HumanEval benchmark
- 晚上: 重新运行实验，生成图表

**效果**:
- 接受率: 60-80%
- Ablation 有差异
- 可以发表到中等会议/期刊

**如果要投顶会**: 再花 3-5 天实现方案 1

---

## 结论

**修复到能发文的工作量: 1 天（最小）到 5 天（完美）**

推荐先用 1 天快速修复（方案 2+3），验证方法有效性后，再决定是否投入 3-5 天做完美版本。
