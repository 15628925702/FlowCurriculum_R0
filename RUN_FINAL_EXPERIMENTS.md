# 完成最后 8% - 实验指令

## 方式 1: 本地模型（推荐，免费）

### 终端 1: 启动 vLLM 服务

```bash
cd /root/flowcurriculum-r0
export MODEL_PATH=/root/models/Qwen2.5-VL-7B-Instruct
bash scripts/start_qwen_server.sh
```

等待服务启动（约 1-2 分钟），看到 "Service is ready" 后继续。

### 终端 2: 运行实验

```bash
cd /root/flowcurriculum-r0
export LOCAL_MODEL_PATH=/root/models/Qwen2.5-VL-7B-Instruct
bash scripts/complete_final_8_percent.sh
```

---

## 方式 2: OpenAI API（$0.75）

### 单终端运行

```bash
cd /root/flowcurriculum-r0
export OPENAI_API_KEY=sk-your-key-here
bash scripts/complete_final_8_percent.sh
```

---

## 手动运行（分步）

如果自动脚本有问题，可以手动执行：

### 步骤 1: 运行大规模实验

```bash
cd /root/flowcurriculum-r0

# 本地模型
export LOCAL_MODEL_PATH=/root/models/Qwen2.5-VL-7B-Instruct
PYTHONPATH=src python scripts/run_large_scale_experiment.py \
  --config configs/large_scale_experiment.json \
  --output runs/large_scale_final

# 或 OpenAI API
export OPENAI_API_KEY=sk-...
PYTHONPATH=src python scripts/run_large_scale_experiment.py \
  --config configs/large_scale_experiment.json \
  --output runs/large_scale_final
```

### 步骤 2: 更新图表

```bash
cd /root/flowcurriculum-r0
bash scripts/generate_all_figures.sh
```

---

## 预期结果

### 实验输出

```
runs/large_scale_final/
├── experiment_results.json    # 总体结果
└── ...
```

### 图表输出

```
paper_figures/
├── phase_portrait.png         # 更新
├── learning_curves.png        # 更新
├── ablation_comparison.md     # 更新
├── benchmark_results.png      # 更新
├── coverage_diversity.png     # 更新
└── error_shift_profile.png    # 更新
```

### 预期指标

- Total tasks: 500
- Acceptance rate: 60-80%
- 所有图表使用真实数据

---

## 故障排除

### vLLM 服务未启动

```bash
# 检查服务
curl http://127.0.0.1:8000/v1/models

# 如果失败，重启服务
pkill -f "vllm"
bash scripts/start_qwen_server.sh
```

### 显存不足

使用更小的模型：

```bash
export MODEL_PATH=/root/models/Qwen2.5-3B-Instruct
bash scripts/start_qwen_server.sh
```

### 实验运行慢

减少任务数（测试用）：

```bash
# 编辑 configs/large_scale_experiment.json
# 改为: "num_rounds": 5, "tasks_per_round": 20
```

---

## 完成后

查看结果：

```bash
# 实验结果
cat runs/large_scale_final/experiment_results.json

# 图表
ls -lh paper_figures/

# 项目状态
cat FINAL_STATUS.md
```

**项目完成度: 92% → 100% ✓**
