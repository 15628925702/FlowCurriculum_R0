# 下一步行动清单

## A 级

- 跑并记录短版 solver-writeback smoke 最终结果
- 跑 full-system / baseline / no-flow 三组全量实验
- 用真实结果刷新主图和结论

## B 级

- 根据全量实验结果补充论文级实验分析
- 统一实验配置命名，清理过时 config
- 视结果决定是否增强 verifier 语义判断

## C 级

- 进一步增强 GRPO 训练日志与对比指标
- 评估是否需要更强的 adapter 生命周期管理

## 当前不要做的事

- 不要再新增平行主线
- 不要把 smoke 结果表述成最终论文结论
- 不要在全量实验前频繁改动核心配置

## 本轮完成标准

1. base model 与 adapter 权重分离
2. solver 支持 adapter reload
3. generator / solver 后端同步
4. group-relative 多样本结构接入
5. repair / dedup 接入 complete loop
6. 留下可直接执行的全量实验命令
