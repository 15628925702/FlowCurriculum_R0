# 下一步行动清单

## A 级（当前正在做）

- ✅ 修复实验区分度问题（已完成：75% 通过率）
- ✅ 修复 verifier 从 gold_calls 构建 oracle_spec（已完成）
- 🔄 修复 GRPO 训练信号问题（正在验证）
- ⏳ 验证 num_updates > 0 后运行完整三组对比实验

## B 级（小规模验证通过后）

- 运行 full-system / baseline / no-flow 全量实验（500 tasks）
- 验证 adapter 写回后 solver 行为确实变化
- 用真实结果刷新主图和结论

## C 级（全量实验后）

- 根据全量实验结果补充论文级实验分析
- 统一实验配置命名，清理过时 config
- 视结果决定是否增强 verifier 语义判断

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
