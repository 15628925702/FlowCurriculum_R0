# FlowCurriculum-R0 发表路线图

**日期**: 2026-04-28  
**当前状态**: 阶段 2 完成，大规模实验运行中

---

## 📊 当前进度

### 已完成 ✓
- ✓ 完整的 Tool-Use 系统（10 个真实 API）
- ✓ Generator/Solver/Verifier 支持工具调用
- ✓ 小规模验证（20 tasks, 35% 接受率）
- ⏳ 大规模实验运行中（500 tasks, 已完成 52/500）

### 实验配置
- **Full System**: 500 tasks, use_tools=true, failure_rate=0.3
- **Ablation configs**: 已准备 baseline 和 no-flow 配置
- **可视化脚本**: 已准备

---

## 🎯 路线 1: 中等会议发表（1-2 天）

### 验收标准

**实验结果**:
- ✓ 大规模实验完成（500 tasks）
- ✓ 接受率 60-80%
- ✓ 基础 ablation（3 个配置）
- ✓ 基础图表（2-3 个）

**必需内容**:
1. **实验结果**
   - Full system: 500 tasks
   - Baseline: 500 tasks（更高 failure_rate）
   - No-flow: 500 tasks

2. **图表**
   - Ablation comparison bar chart
   - Ablation table with delta

3. **分析**
   - 接受率对比
   - 证明方法有效（Full > No-flow > Baseline）
   - 简单的结果讨论

### 待办任务

**今天**:
- [x] 准备 ablation 配置
- [x] 准备可视化脚本
- [ ] 等待大规模实验完成（预计 1-2 小时）
- [ ] 分析结果

**明天**:
- [ ] 运行 ablation_baseline（500 tasks, ~1-2 小时）
- [ ] 运行 ablation_no_flow（500 tasks, ~1-2 小时）
- [ ] 生成所有图表
- [ ] 写实验报告

**完成标志**:
```
✓ 3 个实验完成
✓ 接受率有差异（Full > No-flow > Baseline）
✓ 2-3 个图表
✓ 实验报告
→ 可投中等会议
```

---

## 🚀 路线 2: 顶会发表（额外 3-5 天）

### 验收标准

**实验结果**:
- ✓ 完整 ablation study（6+ 配置）
- ✓ 多次运行（3-5 次）
- ✓ 统计显著性检验
- ✓ 与现有方法对比

**必需内容**:
1. **完整 Ablation Study**
   - Full system
   - No flow
   - No curriculum
   - No richer scorer
   - No OT pairing
   - Baseline
   
2. **多次运行**
   - 每个配置运行 3-5 次
   - 计算均值和标准差
   - T-test 显著性检验

3. **Baseline 对比**
   - 与 ToolBench 对比
   - 与 ReAct 对比
   - 与标准 RL 方法对比

4. **高质量图表**
   - Learning curves（多轮）
   - Phase portrait（curriculum 演化）
   - Ablation comparison（带误差棒）
   - Tool accuracy vs rounds
   - Difficulty progression

5. **深入分析**
   - 每个组件的贡献
   - 失败案例分析
   - Curriculum 质量分析
   - 工具调用模式分析

### 待办任务

**第 3 天**:
- [ ] 运行完整 ablation（6 个配置 × 500 tasks）
- [ ] 第一次重复实验（3 个主要配置）

**第 4 天**:
- [ ] 第二次重复实验
- [ ] 第三次重复实验
- [ ] 统计分析

**第 5 天**:
- [ ] 与 baseline 对比实验
- [ ] 生成所有高质量图表
- [ ] 深入分析

**第 6-7 天**:
- [ ] 完善论文图表
- [ ] 写详细分析
- [ ] 准备 rebuttal 材料

**完成标志**:
```
✓ 6+ ablation 配置
✓ 每个配置 3-5 次运行
✓ 统计显著性检验通过
✓ 与现有方法对比
✓ 5-8 个高质量图表
✓ 深入分析和讨论
→ 可投顶会（NeurIPS/ICLR/ICML）
```

---

## 📋 快速命令

### 检查大规模实验进度
```bash
cd /root/flowcurriculum-r0
wc -l data/buffers/stage2_tool_use_large_scale/*.jsonl
ls -lh runs/stage2_tool_use_large_scale/
```

### 运行 ablation 实验
```bash
# Baseline
export LOCAL_MODEL_PATH=/root/models/Qwen2.5-VL-7B-Instruct
PYTHONPATH=src python scripts/run_large_scale_experiment.py \
  --config configs/ablation_baseline.json \
  --output runs/ablation_baseline

# No-flow
PYTHONPATH=src python scripts/run_large_scale_experiment.py \
  --config configs/ablation_no_flow.json \
  --output runs/ablation_no_flow
```

### 生成图表
```bash
cd /root/flowcurriculum-r0
PYTHONPATH=src python scripts/generate_paper_figures.py
```

---

## 🎓 会议选择建议

### 中等会议（快速发表）
- **优点**: 快速发表，建立记录
- **缺点**: 影响力较小
- **时间**: 1-2 天准备
- **适合**: 想快速发表，后续改进

### 顶会（高影响力）
- **优点**: 高影响力，认可度高
- **缺点**: 需要更多工作，竞争激烈
- **时间**: 额外 3-5 天
- **适合**: 追求质量，有时间打磨

### 推荐策略
1. **先完成中等会议版本**（1-2 天）
2. **评估结果质量**
3. **如果结果很好** → 直接冲击顶会
4. **如果结果一般** → 投中等会议，同时改进

---

## 当前状态总结

**系统完成度**: 95%  
**实验完成度**: 20%（大规模实验运行中）  
**论文就绪度**: 40%（需要 ablation 和图表）

**预计时间线**:
- 中等会议就绪: 1-2 天
- 顶会就绪: 4-7 天

**下一步**: 等待大规模实验完成，然后运行 ablation 实验。
