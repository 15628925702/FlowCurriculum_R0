# EXP-0027: Verbalized Curriculum Loop

**日期**：2026-04-26

**实验 ID**：EXP-0027

## 目标

实现 Phase 4 完整闭环：flow-guided sampling -> verbalization -> execution -> buffer feedback。验证 verbalized prompts 可被 synthetic solver 执行，并将结果收集回 buffer。

## 配置

- `configs/verbalized_loop_smoke.json`

## 实现

### 核心脚本

1. **execute_verbalized_prompts.py**
   - 读取 prompts.jsonl
   - 转换为 TaskRecord
   - 调用 synthetic solver 执行
   - 输出 executions.jsonl

2. **run_verbalized_loop.py**
   - 运行 baseline rounds
   - 构建 source/frontier pools
   - 采样 flow-guided blueprints
   - 转换为 verbalized prompts
   - 执行 prompts
   - 收集结果回 buffer
   - 输出 summary.json

## 结果

### 执行统计

```
Round 1: 10 baseline tasks, 6 succeeded
Round 2: 10 baseline tasks, 8 succeeded; 5 verbalized tasks, 5 succeeded
Round 3: 10 baseline tasks, 10 succeeded; 5 verbalized tasks, 5 succeeded

Total: 30 baseline tasks, 10 verbalized tasks
```

### 示例 Verbalized Tasks

```json
{
  "task_id": "flow-guided-r2-0000",
  "round_id": 2,
  "prompt": "Calculate financial metrics with 1 constraints.",
  "success": true
}
```

### Buffer 更新

- 30 baseline tasks 写入 buffer
- 10 verbalized tasks 写入 buffer
- 40 executions 写入 buffer
- 40 blueprints 写入 buffer

## 分析

### 成功点

1. **完整闭环可运行**：baseline -> flow-guided sampling -> verbalization -> execution -> buffer
2. **Verbalized tasks 可执行**：synthetic solver 可处理 verbalized prompts
3. **结果可收集**：execution 结果可写回 buffer，供后续轮次使用
4. **多轮迭代**：verbalized tasks 可参与后续 source/frontier pool 构建

### 局限性

1. **Solver 仍是 synthetic**：未接真实 Tool-R0 Solver
2. **无 Verifier**：未验证 execution 结果正确性
3. **无 GRPO**：未根据 execution feedback 优化 Generator
4. **Prompt 模板固定**：缺乏多样性和适应性
5. **无 learning gain 计算**：未评估 verbalized tasks 对 Solver 能力提升的贡献

## 结论

Phase 4 verbalized curriculum loop 的第一版闭环已跑通。当前实现验证了 flow-guided sampling -> verbalization -> execution -> buffer 的完整流程，但距离真实 Tool-R0 Generator/Verifier/GRPO 集成还有距离。

## 下一步

1. 接入真实 Tool-R0 Solver
2. 增加 Verifier 验证 execution 结果
3. 实现 GRPO 根据 feedback 优化 Generator
4. 计算 learning gain 评估 curriculum 效果
5. 支持 prompt 模板配置化和多样性
