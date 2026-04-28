# 项目路线图

## 主线阶段

1. Phase 0：代码骨架、配置、schema
2. Phase 1：baseline、buffer、blueprint extractor
3. Phase 2：difficulty scorer
4. Phase 3：blueprint latent flow
5. Phase 4：低风险闭环
6. Phase 5：实验、消融、可视化

## 当前状态

项目已经从早期 scaffold 阶段推进到：

- tool-use 任务链路已接入
- complete loop prototype 已打通
- scorer / flow / sampler 可在线更新
- 大规模实验入口已统一

但论文级最终完成仍取决于：

- solver 更新闭环是否完全对齐 blueprint
- 全量实验和消融是否跑齐
- 主结论是否被严格结果支持

## 判断顺序

先验证：

- richer difficulty feedback 是否有效
- flow 是否更贴近 frontier

再验证：

- end-to-end curriculum loop 是否更强
- benchmark / dynamics / efficiency 证据是否完整

## 当前优先级

当前最高优先级是：

- 完成 canonical 文档与状态维护
- 继续收口 solver 更新闭环
- 运行 full-system / baseline / no-flow 全量实验
