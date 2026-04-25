# 2026-04-26 Phase 1 scorer feature/label 数据管线

## 本次目标

建立 learned scorer 训练前的数据准备链路。

## 本次实际做了什么

- 增加 `DifficultyFeatureRecord`
- 增加 `DifficultyLabelRecord`
- 实现 `build_difficulty_features`
- 实现 `build_delayed_gain_labels`
- `TaskBuffer` 支持 difficulty feature/label 读写
- 导出逻辑使用 replace，避免重复运行污染数据
- 增加 `scripts/export_scorer_data.py`
- 增加 `specs/modules/scorer.md`
- 增加 `EXP-0002_scorer_data_export.md`
- 测试扩展到 10 个

## 验证结果

- `pytest -q`：10 passed
- `run_baseline.py`：通过
- `export_scorer_data.py`：输出 27 条 feature、18 条 label

## 当前结果

scorer 数据准备已可运行。当前 feature/label 仍是 smoke 级代理，不代表最终 scorer 设计。

## 下一步

- 实现 learned scorer MLP
- 实现 scorer train/eval
- 增加 checkpoint 输出
- 增加 scorer 统一接口
