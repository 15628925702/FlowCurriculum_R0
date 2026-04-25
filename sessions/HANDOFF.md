# 当前交接说明

最后更新时间：2026-04-26

## 当前处于什么阶段

项目已经完成第一版代码骨架，并完成 Phase 1 的 baseline/buffer/schema、scorer feature/label 数据管线、learned scorer smoke 训练/评估闭环，以及 round-based train/eval split。当前下一步是 flow pair 数据准备。

## 现在最重要的事情

1. 定义 `LatentPairRecord`
2. 实现 source/frontier pairing scaffold
3. 增加 flow pair 导出脚本
4. 补 `specs/modules/flow.md`

## 最近已经做了什么

- 建立项目根目录
- 建立文档、管理、实验、交接、模板结构
- 写好项目总控文档
- 明确项目主题和边界
- 初始化 git 仓库并切到 `main`
- 建立 Python 包骨架
- 实现核心 schema、JSONL buffer、baseline loop、blueprint extractor、heuristic scorer、frontier sampler、summary prompt verbalizer
- 添加 `configs/smoke.json`
- 添加 `scripts/run_baseline.py` 和 `scripts/run_flow_curriculum.py`
- 添加 4 个单元测试并通过
- baseline 支持 3 轮 synthetic 运行
- buffer 支持 round/domain/source/success/error_type 查询
- buffer 支持 accepted/rejected 和 summary
- `specs/DATA_SCHEMAS.md` 已更新
- 增加 baseline/blueprint 模块规格
- 测试扩展到 7 个并通过
- 增加 `DifficultyFeatureRecord` / `DifficultyLabelRecord`
- 实现 scorer feature/label builder
- 增加 `scripts/export_scorer_data.py`
- 增加 scorer 模块规格和 EXP-0002
- 测试扩展到 10 个并通过
- 实现 `LinearDifficultyScorer`
- 实现 `train_scorer.py` / `eval_scorer.py`
- 增加 `ScorerService`，支持 heuristic/learned 切换
- `run_flow_curriculum.py` 可加载 learned scorer
- 增加 EXP-0003
- 测试扩展到 13 个并通过
- 增加 scorer round-based train/eval split
- 增加 bucket gain correlation
- 测试扩展到 14 个并通过

## 接下来最推荐的动作

- 继续做 flow pair scaffold。

## 当前不要做什么

- 不要直接开始写复杂 verbalizer
- 不要直接开始做大实验
- 不要把当前 heuristic scorer 和 sampler 当成正式算法结论

## 如果要在新对话里继续

先把以下文件给新对话看：

- `README.md`
- `management/PROJECT_STATUS.md`
- `management/NEXT_ACTIONS.md`
- `management/DECISIONS.md`
- `sessions/HANDOFF.md`

## 当前上下文一句话

项目已完成 `Phase 0` 和 Phase 1 的 baseline/buffer/schema/scorer-data/learned-scorer/eval-split，下一步是 flow pair scaffold。
