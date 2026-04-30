# 下一步行动清单

**最后更新**：2026-04-29 20:00

## A 级（立即执行）

### 1. 用修复后的配置重跑 mini 验证（约 30-40 分钟）

**状态**：⏳ 待执行

**目的**：在上全量实验前，先用 5轮×20任务 确认三组实验趋势正确（full_system > no_flow > baseline）

**命令**：
```bash
cd /root/flowcurriculum-r0

# 串行跑三组 mini
python scripts/run_flowcurriculum_complete.py --config configs/baseline_mini_v2.json
python scripts/run_flowcurriculum_complete.py --config configs/no_flow_mini_v2.json
python scripts/run_flowcurriculum_complete.py --config configs/full_system_mini_v2.json
```

**验收标准**：
- [ ] full_system 的 scorer_loss 不卡在 0.1（应在 0.05-0.3 之间变化）
- [ ] full_system 的 flow_pairs > 0（从第 2 轮开始）
- [ ] full_system 的 acceptance_rate 后期趋势 ≥ baseline（不要求每轮都高）
- [ ] 三组实验均无报错

**注意**：mini 规模太小（20任务/轮），方差大，不要过度解读单轮数字，看趋势即可

### 2. 如果 mini 验证通过，重跑全量实验

**状态**：⏳ 等待 mini 验证

**配置文件**（已修复）：
- `configs/baseline_500.json`：failure_rate=0.3, solver_sample_temperature=1.2, samples=3
- `configs/no_flow_500.json`：同上
- `configs/full_system_500.json`：同上

**命令**：
```bash
cd /root/flowcurriculum-r0
bash run_all_experiments.sh
```

**预计时间**：每组 4-6 小时，共 12-18 小时

## B 级（全量实验完成后）

### 3. 结果分析和可视化

- [ ] 对比三组 acceptance_rate 曲线（round 1-10）
- [ ] 验证 scorer_loss 是否在 full_system 中持续下降
- [ ] 验证 flow_pairs 是否随轮次增长
- [ ] 生成论文图表

### 4. 文档更新

- [ ] 更新 PROJECT_STATUS.md 记录实验结果
- [ ] 创建 EXP-0053_full_scale_v2.md 实验报告
- [ ] 更新 FINAL.md 添加有效实验数据

## 已完成 ✅

- ✅ 修复 solver_sample_temperature（0.3 → 1.2）
- ✅ 修复 failure_rate（0.0 → 0.3）
- ✅ 修复 pool 只用 accepted 任务的 bug（改为 all_entries + pass@k）
- ✅ 修复 scorer ranking loss 卡在 0.1 的 bug（改为 MSE on pass@k）
- ✅ quick_full_system smoke 验证通过（scorer_loss 正常，flow_pairs 正常）
- ✅ 三组 mini_v2 配置已创建（5轮×20任务）
- ✅ 三组 quick 配置已创建（3轮×10任务）

## 当前不要做的事

- ❌ 不要直接跑 500-task 实验，先跑 mini 验证趋势
- ❌ 不要用旧的 500-task 结果（baseline=67.8%, no_flow=69%, full_system=64.6%）写论文
- ❌ 不要在实验运行中修改代码
- ❌ 不要同时运行多个实验（单 GPU）


**最后更新**：2026-04-28 23:30

## A 级（立即执行）

### 1. 运行三组全量实验（12-18 小时）

**状态**：⏳ 准备就绪，等待执行

**命令**：
```bash
# 启动 Qwen 服务
/tmp/start_qwen_service.sh

# 实验 1：baseline（4-6 小时）
cd /root/flowcurriculum-r0
python scripts/run_flowcurriculum_complete.py \
    --config configs/baseline_500.json \
    > logs/baseline_500.log 2>&1

# 实验 2：no_flow（4-6 小时）
python scripts/run_flowcurriculum_complete.py \
    --config configs/no_flow_500.json \
    > logs/no_flow_500.log 2>&1

# 实验 3：full_system（4-6 小时）
python scripts/run_flowcurriculum_complete.py \
    --config configs/full_system_500.json \
    > logs/full_system_500.log 2>&1
```

**验证点**：
- [ ] 每组实验完成 10 轮 × 50 任务 = 500 任务
- [ ] Acceptance rate 逐轮提升
- [ ] GRPO loss 逐轮下降
- [ ] Adapter 文件每轮生成（约 91MB）

### 2. 验证训练闭环有效性

**状态**：⏳ 等待全量实验完成

**检查项**：
```bash
# 检查每轮 adapter 是否生成
ls -lh runs/baseline_500/checkpoints/round_*/latest_adapter/adapter_model.safetensors

# 检查 acceptance_rate 是否提升
jq '.round_metrics[] | {round: .round_id, acceptance_rate}' runs/baseline_500/experiment_results.json

# 检查 GRPO loss 是否下降
grep "GRPO" logs/baseline_500.log | grep "loss="
```

**预期结果**：
- Round 1 → Round 10：acceptance_rate 从 ~30% 提升到 ~60-75%
- GRPO loss 从 ~3.0 下降到 ~1.0
- 每轮产生新的 adapter 文件

## B 级（实验完成后）

### 3. 结果分析和可视化

**任务**：
- [ ] 对比三组实验的 acceptance_rate 曲线
- [ ] 分析 flow-guided curriculum 的优势
- [ ] 生成论文图表（learning curves, ablation table）
- [ ] 统计关键指标（最终 acceptance_rate, 训练时间, adapter 大小）

**命令**：
```bash
# 对比 acceptance_rate
echo "=== Baseline ===" && jq '.acceptance_rate' runs/baseline_500/experiment_results.json
echo "=== No Flow ===" && jq '.acceptance_rate' runs/no_flow_500/experiment_results.json
echo "=== Full System ===" && jq '.acceptance_rate' runs/full_system_500/experiment_results.json

# 生成对比图表（如果有脚本）
python scripts/plot_comparison.py \
    --baseline runs/baseline_500/experiment_results.json \
    --no_flow runs/no_flow_500/experiment_results.json \
    --full_system runs/full_system_500/experiment_results.json \
    --output figures/comparison.png
```

### 4. 文档更新

**任务**：
- [ ] 更新 PROJECT_STATUS.md 记录实验结果
- [ ] 更新 FINAL.md 添加实验数据
- [ ] 创建实验报告（EXP-0053_full_scale_experiments.md）
- [ ] 更新 README.md 添加结果摘要

## C 级（可选优化）

### 5. 超参数调优

**条件**：如果实验结果不理想

**调优方向**：
- `solver_sample_temperature`：1.2 → 1.5（增加多样性）
- `failure_rate`：0.3 → 0.4（增加难度）
- `learning_rate`：1e-5 → 5e-6（更稳定训练）
- `batch_size`：8 → 16（加速训练）

### 6. 扩展实验

**条件**：如果基础实验成功

**扩展方向**：
- 增加任务数量：500 → 1000
- 增加训练轮数：10 → 20
- 测试其他领域：restaurant → travel/shopping
- 测试更大模型：Qwen-7B → Qwen-14B

### 7. 代码优化

**优化方向**：
- 并行化任务生成（多进程）
- 优化 GRPO 训练速度（混合精度）
- 减少磁盘 I/O（内存缓存）
- 添加断点续训功能

## 已完成项 ✅

- ✅ 修复实验区分度问题（acceptance_rate: 100% → 50-100%）
- ✅ 修复 verifier 从 gold_calls 构建 oracle_spec
- ✅ 修复 GRPO 训练信号问题（num_updates: 0 → 5）
- ✅ 修复 output 字段访问路径（trace[0]["output"]）
- ✅ 验证 adapter 训练和写回闭环
- ✅ 创建完整实验指令文档
- ✅ 更新所有主要文档（README, RUN_GUIDE, PROJECT_STATUS, FINAL）

## 当前不要做的事

- ❌ 不要再新增平行主线
- ❌ 不要把 smoke 结果表述成最终论文结论
- ❌ 不要在全量实验前频繁改动核心配置
- ❌ 不要在实验运行中修改代码
- ❌ 不要同时运行多个实验（除非有多 GPU）

## 本轮完成标准（已达成）✅

1. ✅ base model 与 adapter 权重分离
2. ✅ solver 支持 adapter reload
3. ✅ generator / solver 后端同步
4. ✅ group-relative 多样本结构接入
5. ✅ repair / dedup 接入 complete loop
6. ✅ 留下可直接执行的全量实验命令

## 下一轮完成标准

1. ⏳ 三组全量实验完成（500 tasks × 3）
2. ⏳ 验证 acceptance_rate 逐轮提升
3. ⏳ 验证 flow-guided curriculum 优于 baseline
4. ⏳ 生成论文级实验图表
5. ⏳ 完成实验报告和结果分析
