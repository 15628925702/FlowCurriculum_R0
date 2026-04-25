# Blueprint 模块规格

## 模块名

`blueprint`

## 目标

从 `TaskRecord` 抽取结构化 `TaskBlueprint`，为 scorer 和 flow 提供连续课程建模的基础表示。

## 当前实现

代码位置：

- `src/flowcurriculum_r0/blueprint/extractor.py`
- `src/flowcurriculum_r0/blueprint/encoder.py`

## 输入

| 输入 | 类型 | 说明 |
|---|---|---|
| `task` | `TaskRecord` | 完整任务对象 |

## 输出

| 输出 | 类型 | 说明 |
|---|---|---|
| `TaskBlueprint` | dataclass | 任务结构画像 |
| `latent` | `list[float]` | deterministic encoder 输出 |

## 当前特征组

- 规格特征：domain、context_type、menu_size、gold_call_count
- 结构特征：call_depth、dependency_density、cross_tool_coupling、parameter_graph_width
- 语言特征：query_length、constraint_count、lexical_specificity、ambiguity_indicator
- 验证特征：grounding_score、parser_robustness、semantic_fragility、repairability

## 当前限制

- 特征仍是启发式
- encoder 是 deterministic placeholder，不是 learned encoder

## 下一步

- 根据更多任务样本校准特征
- 增加特征缺失报告
- 为 learned encoder 预留数据集接口
