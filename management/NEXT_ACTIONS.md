# 下一步行动清单

## 当前最高优先级

### A 级

- 增加 velocity norm / smoothness 指标
- 增加 flow train/eval split
- 增加 flow trajectory 导出脚本

### B 级

- 补充 flow 模块诊断文档
- 增加多步 latent integration scaffold
- 增加 flow-guided sampler 与 frontier replay 的对比报告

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

以下 4 条已完成：

1. trained velocity checkpoint 可加载
2. trajectory sampling 可运行
3. trajectory 指标可输出
4. flow-guided sampler 可被主脚本调用

下一组完成标准：

1. flow train/eval split 可运行
2. velocity norm / smoothness 可输出
3. trajectory 可导出为可检查 JSONL
