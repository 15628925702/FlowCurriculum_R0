# EXP-0026: Blueprint Verbalization Smoke

**日期**：2026-04-26

**实验 ID**：EXP-0026

## 目标

实现 Phase 4 Generator verbalization 的第一版 scaffold，验证 blueprint-to-prompt 转换可运行。

## 配置

无独立配置文件，直接通过单元测试验证。

## 实现

### 核心模块

- `src/flowcurriculum_r0/verbalizer/blueprint_prompt.py`
  - `verbalize_blueprint(blueprint: TaskBlueprint) -> str`
  - `create_task_prompt(blueprint: TaskBlueprint, round_id: int) -> TaskPrompt`
  - `TaskPrompt` dataclass

### 测试

- `tests/test_verbalizer.py`
  - `test_verbalize_blueprint_simple()`：验证简单 travel domain 转换
  - `test_verbalize_blueprint_complex()`：验证复杂 finance domain 转换
  - `test_create_task_prompt()`：验证 TaskPrompt 创建

## 结果

### 测试通过

```
pytest tests/test_verbalizer.py -v
3 passed in 0.03s

pytest -q
46 passed in 0.29s
```

### 示例输出

**Simple travel blueprint**：
- Input: domain="travel", call_depth=1, menu_size=3, constraint_count=0
- Output: "Find travel information."

**Complex finance blueprint**：
- Input: domain="finance", call_depth=3, menu_size=5, constraint_count=2
- Output: "Calculate financial metrics and verify the result using 3 steps. Use 5 tools. Apply 2 constraints."

## 分析

### 成功点

1. blueprint-to-prompt 转换可运行
2. 基于 domain 的模板映射工作正常
3. call_depth、menu_size、constraint_count 可正确反映到 prompt
4. TaskPrompt dataclass 可携带 blueprint 和 metadata

### 局限性

1. 模板固定，缺乏多样性
2. 未考虑其他 blueprint 特征（dependency_density、ambiguity_indicator 等）
3. 未接入真实 Generator
4. 无 control tokens 或 soft prompts

## 结论

Phase 4 Generator verbalization 的第一版 scaffold 已跑通。当前实现是模板占位，足以验证 blueprint -> prompt 转换流程，但距离真实 Tool-R0 Generator 集成还有距离。

## 下一步

1. 接入真实 Tool-R0 Generator
2. 增加更多 blueprint 特征到 prompt
3. 支持 prompt 模板配置化
4. 考虑 control tokens 或 soft prompts
