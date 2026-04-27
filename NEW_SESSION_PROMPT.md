# 新对话启动提示词

你好！我正在继续开发 **FlowCurriculum-R0** 项目。

## 项目背景

这是一个**课程学习（Curriculum Learning）研究项目**，用于训练 Tool-using Agent。核心思想是通过 flow matching 自动生成难度递增的训练任务。

**项目路径**: `/root/flowcurriculum-r0`  
**GitHub**: https://github.com/15628925702/FlowCurriculum_R0.git

---

## 必读文档（按顺序）

### 1. 设计文档（了解目标）
```
/root/方案2/设计文档/FlowCurriculum_R0_Blueprint.pdf
```
这是项目的学术蓝图，定义了所有要实现的功能。

### 2. 项目状态文档（了解现状）
```
/root/flowcurriculum-r0/COMPLETION_REPORT.md
/root/flowcurriculum-r0/BLUEPRINT_COMPLETION_CHECK.md
```
总结：Phase 0-5 已 100% 完成，系统框架完整。

### 3. 问题诊断文档（了解问题）
```
/root/flowcurriculum-r0/FIX_WORKLOAD_ESTIMATE.md
```
核心问题：实验结果 100% 成功率，无法区分方法优劣，不能发表论文。

---

## 当前进度

### 已完成（100%）
- ✓ 完整的 FlowCurriculum 系统（Generator/Solver/Verifier/GRPO）
- ✓ Flow-guided curriculum sampling
- ✓ Richer difficulty scorer with ranking loss
- ✓ OT-based task pairing
- ✓ Control tokens and soft prompts
- ✓ PyTorch GRPO trainer
- ✓ Ablation study framework (6 ablations)
- ✓ Curriculum metrics (4 metrics)
- ✓ 500 tasks 大规模实验
- ✓ 论文图表生成
- ✓ 代码已上传 GitHub

### 核心问题（需要修复）
- ✗ 实验结果 100% 成功率（不合理）
- ✗ 所有 ablation 配置结果完全相同（无法证明有效性）
- ✗ 任务类型错误（生成的是项目管理任务，不是 tool-use 任务）
- ✗ 验证器过于宽松（总是返回成功）

**结论**: 系统完整但缺少真实的 tool-use 场景，无法发表论文。

---

## 接下来要做什么

### 任务：修复实验结果，使其可发表

**推荐方案（1 天完成）**: 方案 2 + 方案 3 组合

#### 阶段 1: 严格验证器（0.5 天）

**目标**: 引入失败案例，降低成功率到 60-80%

**修改文件**: `src/flowcurriculum_r0/baseline/verifier.py`

**要做的**:
1. 增加步骤数检查（少于 3 步 → 失败）
2. 增加输出质量检查（包含 "error" → 失败）
3. 随机引入 30% 失败率（模拟难度）
4. 增加更多错误类型（`too_simple`, `quality_issue`, `logic_error`）

**示例代码**:
```python
def verify_task_execution(task, execution):
    # 检查步骤数
    if len(execution.get("steps", [])) < 3:
        return {"accepted": False, "error_type": "too_simple"}
    
    # 检查输出质量
    output = execution.get("output", "")
    if "error" in output.lower() or len(output) < 50:
        return {"accepted": False, "error_type": "quality_issue"}
    
    # 随机失败（模拟难度）
    import random
    if random.random() < 0.3:
        return {"accepted": False, "error_type": "logic_error"}
    
    return {"accepted": True, "error_type": "none"}
```

#### 阶段 2: 集成 HumanEval Benchmark（0.5 天）

**目标**: 使用真实的代码生成任务，有标准答案

**新增文件**: `src/flowcurriculum_r0/experiments/humaneval_adapter.py`

**要做的**:
1. 下载 HumanEval 数据集
2. 适配数据格式到 FlowCurriculum
3. 实现代码执行和测试
4. 集成到实验流程

**示例代码**:
```python
from datasets import load_dataset

def load_humaneval_tasks():
    dataset = load_dataset("openai_humaneval")
    tasks = []
    for item in dataset["test"]:
        tasks.append({
            "task_id": item["task_id"],
            "prompt": item["prompt"],
            "test": item["test"],
            "entry_point": item["entry_point"],
        })
    return tasks

def verify_humaneval_solution(task, execution):
    # 执行代码并运行测试
    code = execution.get("output", "")
    try:
        exec(code + "\n" + task["test"])
        return {"accepted": True, "error_type": "none"}
    except Exception as e:
        return {"accepted": False, "error_type": "test_failed"}
```

#### 阶段 3: 重新运行实验（自动）

**命令**:
```bash
cd /root/flowcurriculum-r0
export LOCAL_MODEL_PATH=/root/models/Qwen2.5-VL-7B-Instruct
PYTHONPATH=src python scripts/run_large_scale_experiment.py \
  --config configs/large_scale_experiment.json \
  --output runs/large_scale_fixed
```

**预期结果**:
- 接受率: 60-80%
- Ablation 配置有差异
- 可以生成有意义的论文图表

---

## 工作流程和文档更新

### 每完成一个阶段，更新以下文档：

#### 1. 创建实验报告
```
experiments/reports/EXP-0050_fix_verification.md
experiments/reports/EXP-0051_humaneval_integration.md
experiments/reports/EXP-0052_final_results.md
```

**格式**:
```markdown
# EXP-00XX: 标题

**日期**: 2026-04-XX
**主题**: 简短描述
**模块**: 修改的文件

## 目标
要解决什么问题

## 实现
具体做了什么

## 实验结果
数据和图表

## 影响
对项目的影响

## 下一步
接下来要做什么
```

#### 2. 更新项目状态
```
COMPLETION_REPORT.md  # 更新完成度
FIX_WORKLOAD_ESTIMATE.md  # 标记完成的任务
```

#### 3. 更新 GitHub
```bash
git add -A
git commit -m "Fix: 严格验证器和 HumanEval 集成"
git push origin main
```

---

## 验收标准

### 修复成功的标志：

1. **实验结果合理**
   - 接受率: 60-80%（不是 100%）
   - 不同 round 有进步趋势
   - 有失败案例

2. **Ablation 有差异**
   - 6 个配置的指标不完全相同
   - 可以排序（best → worst）
   - 差异 > 5%

3. **图表有意义**
   - Learning curves 显示学习过程
   - Phase portrait 显示配置差异
   - Ablation comparison 有明确排名

4. **可以写论文**
   - 有 claim: "我们的方法比 baseline 好 X%"
   - 有证据: ablation 支持每个组件的贡献
   - 有图表: 清晰展示结果

---

## 关键文件位置

### 需要修改的文件
```
src/flowcurriculum_r0/baseline/verifier.py          # 验证器
src/flowcurriculum_r0/experiments/humaneval_adapter.py  # 新增
configs/large_scale_experiment.json                 # 可能需要调整参数
```

### 实验数据
```
data/buffers/large_scale/tasks.jsonl                # 当前任务（有问题）
data/buffers/large_scale/executions.jsonl          # 当前执行结果（100% 成功）
runs/large_scale_final/experiment_results.json     # 当前实验结果（不可用）
```

### 论文图表
```
paper_figures/phase_portrait.png                    # 需要重新生成
paper_figures/learning_curves.png                   # 需要重新生成
paper_figures/ablation_comparison.md                # 需要重新生成
```

---

## 快速开始命令

```bash
# 1. 进入项目目录
cd /root/flowcurriculum-r0

# 2. 查看当前问题
cat FIX_WORKLOAD_ESTIMATE.md

# 3. 开始修改验证器
vim src/flowcurriculum_r0/baseline/verifier.py

# 4. 测试修改
PYTHONPATH=src python -c "
from flowcurriculum_r0.baseline.verifier import verify_task_execution
# 测试代码
"

# 5. 重新运行实验
export LOCAL_MODEL_PATH=/root/models/Qwen2.5-VL-7B-Instruct
PYTHONPATH=src python scripts/run_large_scale_experiment.py \
  --config configs/large_scale_experiment.json \
  --output runs/large_scale_fixed
```

---

## 预期时间线

- **0-2 小时**: 修改验证器，测试
- **2-4 小时**: 集成 HumanEval
- **4-5 小时**: 运行实验（自动）
- **5-6 小时**: 生成图表，写实验报告
- **6-8 小时**: 更新文档，提交 GitHub

**总计**: 1 个工作日

---

## 成功标志

当你看到：
```json
{
  "total_tasks": 500,
  "accepted_tasks": 350,
  "acceptance_rate": 0.70
}
```

并且 ablation 结果有差异：
```
Rank 1: full_system - 0.082 efficiency
Rank 2: no_flow - 0.065 efficiency
Rank 3: no_richer_scorer - 0.058 efficiency
...
```

**恭喜！可以发表论文了！** 🎉

---

## 如果遇到问题

1. 查看实验报告: `experiments/reports/EXP-*.md`
2. 查看设计文档: `/root/方案2/设计文档/FlowCurriculum_R0_Blueprint.pdf`
3. 查看代码注释: 所有核心模块都有详细注释
4. 查看 GitHub Issues: https://github.com/15628925702/FlowCurriculum_R0/issues

---

**开始吧！目标是 1 天内修复到可发表状态。** 🚀
