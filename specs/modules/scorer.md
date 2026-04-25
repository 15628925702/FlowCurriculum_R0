# Scorer 模块规格

## 模块名

`scorer`

## 目标

为任务估计“当前是否值得训练”的学习价值。第一版先实现数据准备和启发式 scorer，后续替换为 learned scorer。

## 当前实现

代码位置：

- `src/flowcurriculum_r0/scorer/heuristic.py`
- `src/flowcurriculum_r0/scorer/feature_builder.py`
- `src/flowcurriculum_r0/scorer/label_builder.py`
- `src/flowcurriculum_r0/schemas/scorer.py`

脚本：

- `scripts/export_scorer_data.py`

## 输入

| 输入 | 类型 | 说明 |
|---|---|---|
| `TaskBlueprint` | dataclass | 任务结构画像 |
| `TaskExecutionRecord` | dataclass | 当前执行结果 |
| `SolverStateSummary` | dataclass | 当前 Solver 状态 |
| next round records | list | 构造 delayed gain 标签 |

## 输出

| 输出 | 类型 | 说明 |
|---|---|---|
| `DifficultyFeatureRecord` | dataclass | scorer 输入特征 |
| `DifficultyLabelRecord` | dataclass | scorer 训练标签 |
| `score` | float | 启发式学习价值分数 |

## 当前特征

- `pass_k`
- `prediction_entropy`
- `self_consistency`
- `semantic_judge_score`
- `error_type`
- `novelty_score`
- `repairability`
- `risk_score`
- `query_length`
- `call_depth`
- `dependency_density`
- `solver_domain_accuracy`
- `solver_overall_accuracy`

## 当前标签

- `bucket_gain`
- `invalid_delta`
- `semantic_fix_delta`
- `delayed_gain`

当前 `delayed_gain` 公式：

```text
bucket_gain - 0.5 * invalid_delta + 0.25 * semantic_fix_delta
```

## 当前限制

- `prediction_entropy` 仍是基于 bucket accuracy 的代理，不是真实多采样熵
- `semantic_judge_score` 是启发式代理
- `pass_k` 当前只来自单次 synthetic execution

## 下一步

- 增加 learned scorer 模型接口
- 增加 scorer eval：rank correlation、bucket gain correlation
- 将 feature/label 数据用于训练 MLP scorer
