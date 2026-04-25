# 下一步行动清单

## 当前最高优先级

### A 级

- 实现 learned scorer MLP
- 实现 scorer train/eval 脚本
- 增加 scorer checkpoint 输出
- 增加 scorer 统一接口

### B 级

- 增加 scorer eval 指标：rank correlation / bucket gain correlation
- 支持 learned scorer 读取 `runs/smoke/difficulty_features.jsonl` 和 labels
- 增加 scorer 配置文件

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

1. learned scorer 可训练
2. scorer eval 可运行
3. learned scorer checkpoint 可保存
4. heuristic/learned scorer 可通过配置切换
