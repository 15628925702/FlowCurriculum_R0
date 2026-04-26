# Scorer 模块规格

## 模块名

`scorer`

## 目标

为任务估计“当前是否值得训练”的学习价值。当前已经支持启发式 scorer 和标准库实现的 learned linear scorer。

## 当前实现

代码位置：

- `src/flowcurriculum_r0/scorer/heuristic.py`
- `src/flowcurriculum_r0/scorer/feature_builder.py`
- `src/flowcurriculum_r0/scorer/label_builder.py`
- `src/flowcurriculum_r0/scorer/vectorizer.py`
- `src/flowcurriculum_r0/scorer/linear_model.py`
- `src/flowcurriculum_r0/scorer/eval.py`
- `src/flowcurriculum_r0/scorer/service.py`
- `src/flowcurriculum_r0/schemas/scorer.py`

脚本：

- `scripts/export_scorer_data.py`
- `scripts/train_scorer.py`
- `scripts/eval_scorer.py`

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
| checkpoint | JSON | learned linear scorer 权重、vectorizer 和 checkpoint metadata |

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

## 当前模型

第一版 learned scorer 是线性回归模型：

- 输入：标准化数值特征 + domain one-hot + error type one-hot
- 目标：`delayed_gain`
- checkpoint：JSON 文件
- checkpoint metadata：包含 `run_name`、`training_config`、`training_config_hash`、输入文件 fingerprint、`provenance_hash`
- 默认位置：`artifacts/scorer/smoke_linear_scorer.json`

## 当前评估

- `mse`
- `rank_correlation`
- `bucket_gain_correlation`
- round-based train/eval split

## 当前限制

- `prediction_entropy` 仍是基于 bucket accuracy 的代理，不是真实多采样熵
- `semantic_judge_score` 是启发式代理
- `pass_k` 当前只来自单次 synthetic execution
- learned scorer 当前只是轻量基线，不是最终模型
- smoke 数据量很小，eval 指标只能验证接口，不代表真实泛化

## 下一步

- 后续可在同一 `ScorerService` 接口下替换为 MLP 或 PyTorch 模型
- flow 阶段记录 scorer 类型和 checkpoint
