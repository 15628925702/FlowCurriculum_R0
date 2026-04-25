# 2026-04-26 Phase 1 learned scorer smoke

## 本次目标

把 scorer feature/label 数据实际用于训练一个可保存、可评估、可加载的 learned scorer。

## 本次实际做了什么

- 实现 `FeatureVectorizer`
- 实现 `LinearDifficultyScorer`
- 加入数值特征标准化，避免梯度发散
- 实现 `evaluate_predictions` 和 Spearman rank correlation
- 增加 `scripts/train_scorer.py`
- 增加 `scripts/eval_scorer.py`
- 增加 `ScorerService`
- `run_flow_curriculum.py` 支持 `scorer_type=heuristic|learned`
- 增加 `configs/scorer_smoke.json`
- 增加 `configs/smoke_learned.json`
- 增加 `EXP-0003_learned_scorer_smoke.md`

## 验证结果

- `pytest -q`：13 passed
- learned scorer checkpoint 可保存到 `artifacts/scorer/smoke_linear_scorer.json`
- smoke eval：MSE 约 0.00737，rank correlation 约 0.92
- learned scorer 可被 flow curriculum 脚本加载

## 当前结果

learned scorer 基础闭环完成，但当前评估仍在训练样本上进行，不能作为泛化结论。

## 下一步

- 增加 train/eval split
- 增加 bucket gain correlation
- 定义 `LatentPairRecord`
- 开始 flow pairing scaffold
