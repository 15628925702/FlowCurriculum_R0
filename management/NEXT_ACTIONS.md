# 下一步行动清单

## 当前最高优先级

### A 级

- 验证 OT 和 extended diversity dimensions 在更大规模下的优势

### B 级

- 扩展 metadata 到独立 `run_metadata.json`
- 增加 diversity_weight 的自适应调整

### C 级

- 再考虑 PyTorch MLP velocity field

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

以下 3 条已完成：

1. flow train/eval split 可运行
2. velocity norm / smoothness 可输出
3. trajectory 可导出为可检查 JSONL

以下 3 条已完成：

1. 多步 latent integration 可运行
2. flow-guided sampler 与 frontier replay 可同链路对比
3. 对比报告记录 sampled blueprint、frontier alignment、coverage 和 trajectory 指标

下一组完成标准：

1. flow eval protocol 不只依赖单次 smoke split：已初步完成
2. frontier pool 至少能产生跨 domain / difficulty 的 candidate diversity：已初步完成
3. baseline 任务生成能通过配置扩大 domain / tool menu / difficulty 分布：已初步完成
4. sampler comparison 能解释 replay 与 flow-guided 差异来源：已初步完成
5. richer distribution 下有匹配的 scorer/flow checkpoint：已初步完成
6. sampler-level diversity guard 能缓解 flow-guided collapse：已初步完成
7. protocol 有明确验收阈值和 pass/fail 字段：已初步完成
8. protocol 覆盖 deterministic multisplit scenarios：已初步完成
9. protocol 支持 checkpoint compatibility：已初步完成
10. checkpoint metadata / fingerprint：已完成
11. protocol 覆盖真正 seed 维度：已完成
12. diversity-aware pairing / matching：已完成

下一组目标：

1. 验证 OT 和 extended diversity dimensions 在更大规模下的优势
2. 扩展 metadata 到独立 `run_metadata.json`
3. 增加 diversity_weight 的自适应调整

已完成的目标：

1. OT pairing 或 bucket-wise OT 实现
2. 更多 diversity 维度（menu size、constraint count）
3. synthetic solver 成功率和 error distribution 配置化
4. 补充 flow 模块诊断文档

已完成的追溯性标准：

1. runs 输出包含 config、git commit、dirty 状态、command metadata
