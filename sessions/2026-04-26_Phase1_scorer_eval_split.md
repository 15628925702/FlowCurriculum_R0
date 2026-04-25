# 2026-04-26 Phase 1 scorer eval split

## 本次目标

让 scorer 评估不再只报训练集自评，并补充 bucket gain correlation。

## 本次实际做了什么

- 增加 `split_features_and_labels_by_round`
- `train_scorer.py` 支持 round-based train/eval split
- `eval_scorer.py` 输出 all/train/eval 三组指标
- `evaluate_predictions` 增加 `bucket_gain_correlation`
- 增加测试覆盖 split 和新指标
- 更新 EXP-0003、scorer 模块规格、项目状态与交接文档

## 验证结果

- `pytest -q`：14 passed
- train split：9 feature/label pairs
- eval split：9 feature/label pairs
- eval MSE 约 0.0767
- eval rank correlation 约 0.281

## 当前结果

scorer 评估口径更可信，但 smoke 数据量太小，指标只用于验证接口。

## 下一步

- 定义 `LatentPairRecord`
- 实现 source/frontier pairing scaffold
- 增加 flow pair 导出脚本
