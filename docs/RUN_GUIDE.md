# 运行指南

## 前置准备

### 1. 安装依赖

```bash
cd /root/flowcurriculum-r0
pip install -e .
```

### 2. 启动 Qwen 服务（必需）

FlowCurriculum-R0 需要本地 vLLM 服务支持 LoRA adapter 动态加载。

```bash
# 方式 1：使用启动脚本（推荐）
/tmp/start_qwen_service.sh

# 方式 2：手动启动
nohup python -m vllm.entrypoints.openai.api_server \
    --model /root/models/Qwen2.5-VL-7B-Instruct \
    --host 0.0.0.0 \
    --port 8000 \
    --gpu-memory-utilization 0.9 \
    --max-model-len 4096 \
    --enable-lora \
    --max-lora-rank 64 \
    > /tmp/qwen_service.log 2>&1 &

# 等待服务启动（约 30 秒）
sleep 30

# 验证服务
curl http://localhost:8000/v1/models
```

**重要参数说明**：
- `--enable-lora`：启用 LoRA adapter 支持（必需）
- `--max-lora-rank 64`：支持最大 rank=64 的 adapter
- `--gpu-memory-utilization 0.9`：GPU 显存利用率

### 3. 环境变量（可选）

```bash
export LOCAL_MODEL_PATH=/root/models/Qwen2.5-VL-7B-Instruct
export LOCAL_MODEL_BASE_URL=http://127.0.0.1:8000/v1
```

## 快速测试

### Smoke Test（5 分钟）

验证训练闭环是否正常工作：

```bash
cd /root/flowcurriculum-r0

python scripts/run_flowcurriculum_complete.py \
    --config configs/writeback_test.json

# 检查结果
cat runs/writeback_test/experiment_results.json

# 检查 adapter 是否生成
ls -lh runs/writeback_test/checkpoints/latest_adapter/
```

**预期输出**：
- 3 轮实验完成
- 每轮 acceptance_rate 逐步提升
- 生成 adapter_model.safetensors（约 91MB）

## 全量实验

### 三组对比实验

FlowCurriculum-R0 通过三组实验验证有效性：

| 实验组 | use_flow | warmup_rounds | 说明 |
|--------|----------|---------------|------|
| baseline_500 | false | 10 | 无 flow、无 curriculum（纯 Tool-R0） |
| no_flow_500 | false | 2 | 有 curriculum、无 flow matching |
| full_system_500 | true | 2 | 完整 FlowCurriculum |

每组实验：10 轮 × 50 任务 = 500 任务

### 运行实验（串行，12-18 小时）

```bash
cd /root/flowcurriculum-r0
mkdir -p logs

# 实验 1：baseline（4-6 小时）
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

### 并行运行（需要多 GPU）

如果有 3 个 GPU，可以并行运行：

```bash
# GPU 0: baseline
CUDA_VISIBLE_DEVICES=0 python scripts/run_flowcurriculum_complete.py \
    --config configs/baseline_500.json > logs/baseline_500.log 2>&1 &

# GPU 1: no_flow
CUDA_VISIBLE_DEVICES=1 python scripts/run_flowcurriculum_complete.py \
    --config configs/no_flow_500.json > logs/no_flow_500.log 2>&1 &

# GPU 2: full_system
CUDA_VISIBLE_DEVICES=2 python scripts/run_flowcurriculum_complete.py \
    --config configs/full_system_500.json > logs/full_system_500.log 2>&1 &
```

**并行时间**：4-6 小时

## 监控实验进度

### 实时查看日志

```bash
# 查看最新日志
tail -f logs/baseline_500.log

# 查看关键指标
tail -f logs/baseline_500.log | grep -E "(Round|accepted|GRPO)"

# 每 10 秒刷新统计
watch -n 10 "tail -20 logs/baseline_500.log | grep -E '(Round|accepted|GRPO)'"
```

### 检查进程状态

```bash
# 查看运行中的实验
ps aux | grep run_flowcurriculum_complete

# 查看 GPU 使用情况
nvidia-smi

# 查看磁盘空间
df -h
```

## 查看结果

### 实验结果文件

```bash
# 查看完整结果
cat runs/baseline_500/experiment_results.json
cat runs/no_flow_500/experiment_results.json
cat runs/full_system_500/experiment_results.json

# 对比 acceptance_rate
echo "=== Baseline ===" && jq '.acceptance_rate' runs/baseline_500/experiment_results.json
echo "=== No Flow ===" && jq '.acceptance_rate' runs/no_flow_500/experiment_results.json
echo "=== Full System ===" && jq '.acceptance_rate' runs/full_system_500/experiment_results.json

# 查看每轮指标
jq '.round_metrics[] | {round: .round_id, acceptance_rate}' runs/full_system_500/experiment_results.json
```

### Adapter 训练历史

```bash
# 查看每轮的 adapter 元数据
for round in runs/baseline_500/checkpoints/round_*/latest_adapter/adapter_metadata.json; do
    echo "=== $round ==="
    cat $round
done

# 查看 adapter 文件大小
ls -lh runs/baseline_500/checkpoints/latest_adapter/adapter_model.safetensors
```

## 故障排查

### Qwen 服务未启动

```bash
# 检查服务状态
ps aux | grep vllm

# 查看服务日志
tail -100 /tmp/qwen_service.log

# 重启服务
pkill -f vllm
/tmp/start_qwen_service.sh
```

### 实验中断

```bash
# 查看错误日志
tail -100 logs/baseline_500.log

# 检查 GPU 内存
nvidia-smi

# 清理 GPU 显存
pkill -f python
```

### 磁盘空间不足

```bash
# 检查磁盘空间
df -h

# 清理旧实验
rm -rf runs/baseline_smoke*
rm -rf runs/*_test

# 清理日志
rm -f logs/*.log
```

### GRPO 训练失败

```bash
# 检查训练日志
grep "GRPO" logs/baseline_500.log

# 查看 adapter 是否生成
ls -lh runs/baseline_500/checkpoints/latest_adapter/

# 查看训练元数据
cat runs/baseline_500/checkpoints/latest_adapter/adapter_metadata.json
```

## 运行测试

```bash
# 运行所有测试
pytest -q

# 运行特定测试
pytest tests/test_baseline.py -v

# 运行带覆盖率的测试
pytest --cov=src/flowcurriculum_r0 --cov-report=html
```

## 配置说明

### 关键配置参数

```json
{
  "num_rounds": 10,                    // 训练轮数
  "tasks_per_round": 50,               // 每轮任务数
  "warmup_rounds": 2,                  // 预热轮数（不使用 curriculum）
  "solver_samples_per_task": 3,        // 每个任务采样数（用于 GRPO）
  "solver_sample_temperature": 1.2,    // 采样温度（越高越多样）
  "use_flow": true,                    // 是否使用 flow matching
  "verifier": {
    "strict": true,                    // 严格验证模式
    "failure_rate": 0.3                // 随机失败率（增加难度）
  },
  "learning_rate": 1e-5,               // GRPO 学习率
  "batch_size": 8,                     // 训练批次大小
  "grpo_epochs": 1                     // GRPO 训练轮数
}
```

### 配置文件位置

- `configs/baseline_500.json`：baseline 实验配置
- `configs/no_flow_500.json`：no_flow 实验配置
- `configs/full_system_500.json`：full_system 实验配置
- `configs/writeback_test.json`：快速测试配置

## 相关文档

- [management/PROJECT_STATUS.md](../management/PROJECT_STATUS.md)：项目当前状态
- [management/NEXT_ACTIONS.md](../management/NEXT_ACTIONS.md)：下一步行动
- [实验指令.md](../实验指令.md)：详细实验指令
- [docs/API_INTEGRATION.md](API_INTEGRATION.md)：API 集成说明
