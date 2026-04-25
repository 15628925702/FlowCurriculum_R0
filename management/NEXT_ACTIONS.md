# 下一步行动清单

## 当前最高优先级

### A 级

- 扩展 baseline loop 支持多轮运行
- 完善 `specs/DATA_SCHEMAS.md`
- 为 smoke run 生成正式实验报告
- 增加 task buffer 查询能力：按 `round/domain/error_type`

### B 级

- 增加 `runs/` 下的实验输出结构
- 增加 module spec：`baseline.md`、`blueprint.md`
- 增加 smoke CLI 输出到 JSON 文件的能力

### C 级

- 增加更细的 blueprint extractor 测试
- 增加 solver state summary 测试
- 增加 metrics 测试

## 不要提前做的事

- 不要一开始做 fancy verbalization
- 不要一开始设计 joint training
- 不要把当前 heuristic scorer 当成最终 scorer
- 不要把当前 sampler 当成正式 flow model

## 本周目标

- 让项目从“可运行骨架”进入“可积累数据的 baseline 阶段”

## 本周完成标准

只要下面 4 条完成，就算本周推进合格：

1. baseline 可运行多轮
2. buffer 查询能力补齐
3. schema 文档和代码一致
4. smoke 实验被正式登记
