# 里程碑

## M0：项目启动完成

状态：`已完成`

完成标志：

- 项目根目录建立
- 文档体系建立
- 总控文件存在

## M1：Phase 0 完成

状态：`已完成`

完成标志：

- 代码仓骨架存在
- 配置系统存在
- schema 初版存在
- baseline 运行入口明确
- 单元测试通过
- smoke 脚本可运行

## M2：Phase 1 完成

状态：`进行中`

完成标志：

- baseline loop 可运行
- task buffer 可记录
- blueprint extractor 初版可用
- 错误分类初版可用
- 多轮 baseline 可运行
- buffer 可按 round/domain/error 查询

当前已完成：

- 多轮 baseline
- buffer 查询和 summary
- schema 文档对齐
- baseline/blueprint 模块规格
- scorer feature/label schema
- scorer feature/label builder
- scorer 数据导出脚本
- learned scorer train/eval smoke
- scorer checkpoint 和 service 切换
- scorer train/eval split
- bucket gain correlation
- flow pair schema
- source/frontier nearest pairing
- flow pair 导出脚本
- flow training record schema
- flow trainer smoke

待完成：

- trajectory sampler
- flow-guided curriculum integration

## M3：Phase 2 完成

状态：`未开始`

完成标志：

- scorer 特征与标签管线可运行
- scorer 初版训练完成
- scorer 对 delayed gain 有可解释相关性

## M4：Phase 3 完成

状态：`未开始`

完成标志：

- blueprint encoder 可用
- source/frontier pools 可构造
- flow 模型可训练
- flow 采样可用

## M5：Phase 4 完成

状态：`未开始`

完成标志：

- flow-guided curriculum 闭环可运行
- end-to-end 低风险版本至少多轮可跑

## M6：Phase 5 完成

状态：`未开始`

完成标志：

- 主实验完成
- 消融完成
- 课程指标完整
- 论文主图材料具备
