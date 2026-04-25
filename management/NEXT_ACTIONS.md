# 下一步行动清单

## 当前最高优先级

### A 级

- 定义 `FlowTrainingRecord`
- 实现 flow training sample builder
- 实现 first flow trainer scaffold
- 增加 flow training smoke 脚本

### B 级

- 增加 flow pairing 可视化数据输出
- 增加 flow loss 指标
- 增加 trajectory smoothness 指标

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

1. flow training sample schema 落地
2. flow sample builder 可运行
3. flow trainer smoke 可运行
4. flow loss 指标可输出
