# FlowCurriculum-R0 下一步行动指南

## 当前状态

- **工程完成度**: 88%
- **论文完成度**: 72%
- **核心系统**: 全部实现并验证 ✓
- **剩余工作**: 大规模验证 + 论文图表

---

## 立即执行（完成最后 12%）

### 1. 设置 API Key
```bash
export OPENAI_API_KEY=sk-your-key-here
```

### 2. 运行大规模实验（~1-2 小时）
```bash
cd /root/flowcurriculum-r0
PYTHONPATH=src python scripts/run_large_scale_experiment.py \
  --config configs/large_scale_experiment.json \
  --output runs/large_scale
```

预期结果：
- 500 tasks (10 rounds × 50)
- Acceptance rate: ~60-80%
- GRPO training metrics
- Curriculum progression data

### 3. 生成论文图表
```bash
# Phase portrait
PYTHONPATH=src python -c "
from flowcurriculum_r0.visualization.curriculum_portrait import plot_curriculum_phase_portrait
from flowcurriculum_r0.common.jsonl import read_jsonl

results = list(read_jsonl('runs/ablation_study/ablation_results.jsonl'))
plot_curriculum_phase_portrait(results, 'paper_figures/phase_portrait.png')
"

# Ablation comparison
PYTHONPATH=src python -c "
from flowcurriculum_r0.experiments.comparison import generate_ablation_report

generate_ablation_report(
    'runs/ablation_study/ablation_results.jsonl',
    'paper_figures/ablation_report.md'
)
"
```

### 4. 验证 PyTorch GRPO（需 GPU）
```bash
# 修改配置启用 PyTorch GRPO
# configs/large_scale_experiment.json: "use_pytorch_grpo": true

PYTHONPATH=src python scripts/run_large_scale_experiment.py \
  --config configs/large_scale_experiment.json \
  --output runs/large_scale_pytorch
```

---

## 论文图表清单

### 必需图表（6 个）

1. **Phase Portrait** (已实现)
   - X 轴: Saturation delay
   - Y 轴: Learning gain efficiency
   - 点: 各 ablation 配置

2. **Learning Curves** (需生成)
   - X 轴: Round
   - Y 轴: Acceptance rate
   - 线: Full system vs ablations

3. **Error Shift Profile** (已实现)
   - X 轴: Error type
   - Y 轴: Proportion change
   - 柱状图

4. **Coverage Diversity** (已实现)
   - X 轴: Round
   - Y 轴: Domain entropy
   - 折线图

5. **Ablation Comparison** (已实现)
   - 表格: 各 ablation 的 4 个 metrics
   - 排名

6. **Benchmark Results** (需运行)
   - X 轴: Difficulty
   - Y 轴: Success rate
   - 分组柱状图（各 domain）

### 补充图表（可选）

7. **Pass@K Entropy**
   - X 轴: Task difficulty
   - Y 轴: Entropy
   - 散点图

8. **GRPO Training Loss**
   - X 轴: Training step
   - Y 轴: Loss
   - 折线图

---

## 实验检查清单

- [ ] 大规模实验运行完成（500 tasks）
- [ ] Ablation study 结果收集（6 ablations）
- [ ] Benchmark 评估完成（60 tasks）
- [ ] PyTorch GRPO 验证（需 GPU）
- [ ] 6 个必需图表生成
- [ ] 实验数据汇总表格
- [ ] 性能对比分析

---

## 论文章节对应

### 3. Method
- ✓ Flow-guided sampling (Phase 3)
- ✓ Richer difficulty scorer (Phase 2)
- ✓ OT-based pairing (Phase 3)
- ✓ Control tokens (Phase 4)

### 4. Experiments
- ⚠️ 4.1 Setup: 需补充大规模实验设置
- ⚠️ 4.2 Main Results: 需 500-task 实验数据
- ✓ 4.3 Ablation Study: 框架已完成
- ⚠️ 4.4 Analysis: 需生成图表

### 5. Results
- ⚠️ 5.1 Learning Efficiency: 需 phase portrait
- ⚠️ 5.2 Curriculum Quality: 需 coverage/error shift
- ⚠️ 5.3 Ablation Analysis: 需运行实验
- ⚠️ 5.4 Benchmark: 需评估结果

---

## 时间估算

| 任务 | 时间 | 依赖 |
|------|------|------|
| 设置 API key | 1 分钟 | - |
| 大规模实验 | 1-2 小时 | API key |
| 生成图表 | 10 分钟 | 实验数据 |
| PyTorch GRPO | 30 分钟 | GPU |
| 数据汇总 | 20 分钟 | 所有实验 |
| **总计** | **2-3 小时** | API key + GPU |

---

## 成本估算

### OpenAI API 成本
- 500 tasks × 2 calls (generate + solve) = 1000 calls
- 平均 ~500 tokens/call
- GPT-3.5-turbo: $0.0015/1K tokens
- **预估成本**: ~$0.75

### GPU 成本（PyTorch GRPO）
- 训练时间: ~30 分钟
- AWS p3.2xlarge: $3.06/hour
- **预估成本**: ~$1.50

**总成本**: ~$2.25

---

## 快速验证（无需 API key）

如果暂时没有 API key，可以：

1. **使用现有数据生成图表**
```bash
cd /root/flowcurriculum-r0
PYTHONPATH=src python -c "
from flowcurriculum_r0.visualization.curriculum_portrait import plot_curriculum_phase_portrait
from flowcurriculum_r0.common.jsonl import read_jsonl

# 使用已有的 ablation 数据
results = list(read_jsonl('runs/ablation_study/ablation_results.jsonl'))
plot_curriculum_phase_portrait(results, 'paper_figures/phase_portrait.png')
print('✓ Phase portrait generated')
"
```

2. **运行 placeholder 模式实验**
```bash
# 不设置 API key，使用 placeholder
PYTHONPATH=src python scripts/run_large_scale_experiment.py \
  --config configs/large_scale_experiment.json \
  --output runs/large_scale_placeholder
```

3. **生成模拟数据图表**
```bash
PYTHONPATH=src python -c "
# 创建模拟数据用于图表测试
import json
from pathlib import Path

mock_results = [
    {'name': 'full_system', 'learning_gain_efficiency': 0.08, 'saturation_delay': 7},
    {'name': 'no_flow', 'learning_gain_efficiency': 0.05, 'saturation_delay': 9},
    {'name': 'no_richer_scorer', 'learning_gain_efficiency': 0.06, 'saturation_delay': 8},
]

Path('paper_figures').mkdir(exist_ok=True)
Path('paper_figures/mock_results.json').write_text(json.dumps(mock_results, indent=2))
print('✓ Mock data created')
"
```

---

## 完成标准

项目达到 **100% 完成** 需要：

- [x] 所有核心组件实现
- [x] 端到端系统验证
- [ ] 大规模实验数据（500 tasks）
- [ ] 6 个必需图表
- [ ] Ablation study 结果
- [ ] Benchmark 评估结果
- [ ] 性能对比表格

当前: **88%** → 目标: **100%**

---

## 联系与支持

- **项目路径**: `/root/flowcurriculum-r0`
- **文档**: `experiments/reports/`
- **配置**: `configs/`
- **脚本**: `scripts/`

如有问题，检查：
1. `PROJECT_SUMMARY.md` - 项目总览
2. `experiments/reports/EXP-0047_system_validation.md` - 最新验证报告
3. `runs/` - 实验结果目录
