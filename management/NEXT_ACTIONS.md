# 下一步行动清单

## 当前最高优先级

### A 级

- 定义 `DifficultyFeatureRecord` / `DifficultyLabelRecord`
- 实现 scorer feature builder
- 实现 delayed learning gain label builder
- 增加 scorer 数据导出脚本

### B 级

- 补 `specs/modules/scorer.md`
- 增加 learned scorer 的统一接口
- 增加 scorer eval 指标：rank correlation / bucket gain correlation

### C 级

- 给 `runs/` 输出增加 run metadata
- 给 baseline 领域/工具菜单做配置化

## 不要提前做的事

- 不要一开始做 fancy verbalization
- 不要一开始设计 joint training
- 不要把当前 heuristic scorer 当成最终 scorer
- 不要把当前 sampler 当成正式 flow model

## 本周目标

- 让项目从“可运行骨架”进入“可积累数据的 baseline 阶段”

## 本周完成标准

只要下面 4 条完成，就算本周推进合格：

1. scorer feature/label schema 落地
2. scorer 数据集可从 smoke buffer 生成
3. feature/label builder 测试通过
4. scorer 模块规格写入文档
