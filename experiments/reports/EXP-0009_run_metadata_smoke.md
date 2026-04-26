# EXP-0009 Run Metadata Smoke

## 日期

2026-04-26

## 目标

补齐设计文档中“日志与指标记录可追溯”的基础要求：

- summary JSON 包含 config path
- summary JSON 包含 config snapshot
- summary JSON 包含 git commit / branch / dirty 状态
- summary JSON 包含启动 command

## 配置

多配置：

- `configs/smoke.json`
- `configs/scorer_smoke.json`
- `configs/flow_pair_smoke.json`
- `configs/flow_train_smoke.json`
- `configs/smoke_learned.json`
- `configs/sampler_compare_smoke.json`

## 运行命令

```bash
PYTHONPATH=src python scripts/run_baseline.py --config configs/smoke.json
PYTHONPATH=src python scripts/export_scorer_data.py --config configs/smoke.json
PYTHONPATH=src python scripts/train_scorer.py --config configs/scorer_smoke.json
PYTHONPATH=src python scripts/eval_scorer.py --config configs/scorer_smoke.json
PYTHONPATH=src python scripts/export_flow_pairs.py --config configs/flow_pair_smoke.json
PYTHONPATH=src python scripts/export_flow_training_data.py --config configs/flow_train_smoke.json
PYTHONPATH=src python scripts/train_flow.py --config configs/flow_train_smoke.json
PYTHONPATH=src python scripts/export_flow_trajectory.py --config configs/flow_train_smoke.json
PYTHONPATH=src python scripts/run_flow_curriculum.py --config configs/smoke_learned.json
PYTHONPATH=src python scripts/compare_samplers.py --config configs/sampler_compare_smoke.json
```

## 结果

以下 summary 已包含 `metadata` 字段：

- `runs/smoke/baseline_summary.json`
- `runs/smoke/scorer_data_summary.json`
- `runs/smoke/scorer_eval.json`
- `runs/smoke/flow_pair_summary.json`
- `runs/smoke/flow_train_summary.json`
- `runs/smoke/flow_trajectory_summary.json`
- `runs/smoke_learned/flow_curriculum_summary.json`
- `runs/smoke_compare/sampler_comparison_summary.json`

## 指标

`metadata` 当前包含：

- `timestamp_utc`
- `command`
- `config_path`
- `config`
- `git.commit`
- `git.branch`
- `git.dirty`

## 异常与问题

- 本次 smoke 运行时 `git.dirty=true`，因为 metadata 功能本身还未提交。提交后再次运行会记录新的 commit。
- metadata 目前覆盖 JSON summary，不覆盖 JSONL 数据行。

## 结论

run metadata scaffold 已跑通。后续正式实验可以直接从 summary JSON 追溯配置、命令和代码版本。

## 下一步

- 增加更严格的 flow eval protocol
- 增加 frontier candidate diversity
- 需要时把 metadata 扩展到 JSONL header 或独立 `run_metadata.json`
