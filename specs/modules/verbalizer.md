# Verbalizer 模块规格

## 职责

将 TaskBlueprint 转换为自然语言任务描述，作为 Generator 输入。

## 核心接口

### verbalize_blueprint

```python
def verbalize_blueprint(blueprint: TaskBlueprint) -> str
```

将 TaskBlueprint 转换为自然语言任务描述。

**输入**：
- `blueprint: TaskBlueprint`：任务蓝图

**输出**：
- `str`：自然语言任务描述

**实现策略**：
- 基于 domain 选择模板
- 根据 call_depth 添加验证步骤描述
- 根据 menu_size 添加工具数量描述
- 根据 constraint_count 添加约束描述

### create_task_prompt

```python
def create_task_prompt(blueprint: TaskBlueprint, round_id: int) -> TaskPrompt
```

创建包含 prompt、blueprint 和 metadata 的 TaskPrompt 对象。

**输入**：
- `blueprint: TaskBlueprint`：任务蓝图
- `round_id: int`：当前轮次

**输出**：
- `TaskPrompt`：包含 prompt、blueprint 和 metadata

## 数据结构

### TaskPrompt

```python
@dataclass(frozen=True, slots=True)
class TaskPrompt:
    prompt: str
    blueprint: TaskBlueprint
    metadata: dict[str, Any]
```

## 当前实现

- 基于 domain 的模板映射（travel、finance、calendar、logistics、weather、email）
- call_depth > 1 时添加验证步骤描述
- menu_size 描述工具数量
- constraint_count 描述约束数量

## 局限性

- 模板固定，缺乏多样性
- 未考虑其他 blueprint 特征（dependency_density、ambiguity_indicator 等）
- 未接入真实 Generator
- 无 control tokens 或 soft prompts

## 下一步

1. 接入真实 Tool-R0 Generator
2. 增加更多 blueprint 特征到 prompt
3. 支持 prompt 模板配置化
4. 考虑 control tokens 或 soft prompts
