# 下一步行动清单

## A 级

- 完成 solver 训练结果写回当前在线 solver 的闭环
- 让 GRPO 训练对象与在线 solver 使用同一底模/adapter 体系
- 在 complete loop 中补齐 repair / dedup
- 跑 full-system / baseline / no-flow 全量实验

## B 级

- 更新论文图表使用最新真实实验数据
- 统一实验配置命名，清理过时 config
- 扩展 run metadata 到独立 `run_metadata.json`

## C 级

- 再考虑更强 verifier 或 semantic judge 集成
- 评估是否需要更强的 adapter 管理和 checkpoint 切换机制

## 当前不要做的事

- 不要再新增平行实现主线
- 不要再把根目录当作状态文档堆放区
- 不要把 smoke 结果表述成最终论文结果

## 本轮完成标准

1. 根目录散乱 markdown 收敛到 canonical 文档体系
2. v1 快照保留，v2 继续开发
3. 主循环文档、状态、实验索引全部更新到最新
