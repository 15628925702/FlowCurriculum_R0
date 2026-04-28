# 里程碑

## M0：项目启动完成

状态：`已完成`

## M1：Phase 0 完成

状态：`已完成`

完成标志：

- repo 骨架稳定
- 配置系统存在
- schema 初版存在
- baseline / scorer / flow 基础测试通过

## M2：Phase 1-3 基础模块完成

状态：`已完成`

完成标志：

- baseline loop 可运行
- buffer / blueprint extractor 可用
- scorer 数据管线和训练可运行
- blueprint latent flow / pairing / sampler 可运行

## M3：complete loop prototype 打通

状态：`已完成`

完成标志：

- warm-up rounds 可运行
- accepted blueprint 历史池可构造
- flow-guided sampling 接入主循环
- scorer / flow 在线更新可执行
- local Qwen smoke 可跑通

## M4：solver 写回闭环完成

状态：`未完成`

完成标志：

- GRPO 训练结果能写回当前在线 solver
- 训练对象与在线 solver 一致
- 下一轮 solver 行为确实受新权重/adapter 影响

## M5：论文级主实验完成

状态：`未完成`

完成标志：

- full-system / baseline / no-flow 全量实验完成
- 关键消融齐全
- 课程指标和图表使用真实数据更新

## M6：blueprint 最终对齐

状态：`未完成`

完成标志：

- 代码闭环、实验闭环、文档闭环三者一致
- 对照设计文档后，无关键能力缺口
