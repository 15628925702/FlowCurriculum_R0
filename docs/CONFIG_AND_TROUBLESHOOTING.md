# FlowCurriculum-R0 配置指南与故障排查

**最后更新**: 2026-04-28

---

## 📋 目录

1. [Backend 配置说明](#backend-配置说明)
2. [GPU 显存管理](#gpu-显存管理)
3. [常见问题与解决方案](#常见问题与解决方案)
4. [配置参数详解](#配置参数详解)
5. [性能优化建议](#性能优化建议)

---

## Backend 配置说明

### 1. 本地模型 vs vLLM 服务

FlowCurriculum-R0 支持两种运行模式：

#### 模式 1: 本地直接加载（推荐）

```json
{
  "generator_backend": "hf_local_base",
  "solver_backend": "hf_local_adapter",
  "local_model_path": "/root/models/Qwen2.5-VL-7B-Instruct"
}
```

**特点**：
- ✅ 不需要启动 vLLM 服务
- ✅ 直接使用 HuggingFace Transformers 加载模型
- ✅ 支持 LoRA adapter 动态加载
- ⚠️ 需要管理 GPU 显存（见下文）

**适用场景**：
- 单 GPU 环境
- 需要频繁训练和推理切换
- 不需要高并发推理

#### 模式 2: vLLM API 服务

```json
{
  "generator_backend": "openai",
  "solver_backend": "openai",
  "generator_model": "Qwen2.5-VL-7B-Instruct",
  "solver_model": "Qwen2.5-VL-7B-Instruct",
  "api_base": "http://localhost:8000/v1"
}
```

**特点**：
- ✅ 高性能推理
- ✅ 支持并发请求
- ✅ 自动管理显存
- ❌ 需要单独启动 vLLM 服务
- ❌ 训练时需要停止服务

**适用场景**：
- 多 GPU 环境
- 需要高并发推理
- 推理和训练分离

---

## GPU 显存管理

### 问题：训练时 GPU OOM

**症状**：
```
torch.OutOfMemoryError: CUDA out of memory. Tried to allocate 130.00 MiB. 
GPU 0 has a total capacity of 23.53 GiB of which 18.56 MiB is free.
```

**原因**：
使用 `hf_local_base` 和 `hf_local_adapter` 时：
1. Generator 和 Solver 在推理阶段加载模型到 GPU
2. GRPO 训练时又要加载完整模型
3. 两者同时占用显存导致 OOM

**解决方案**：

已在 `flowcurriculum_complete.py` 中实现自动显存清理：

```python
# 训练前清理显存
import gc
if hasattr(generator, 'model') and generator.model is not None:
    del generator.model
    generator.model = None
if hasattr(solver, 'model') and solver.model is not None:
    del solver.model
    solver.model = None
gc.collect()
if torch.cuda.is_available():
    torch.cuda.empty_cache()
```

**验证**：
```bash
# 训练前后检查显存
nvidia-smi --query-gpu=memory.used,memory.total --format=csv
```

### 显存占用估算

| 组件 | 显存占用 | 说明 |
|------|----------|------|
| Qwen2.5-VL-7B (FP16) | ~14GB | 推理模型 |
| Qwen2.5-VL-7B (4-bit) | ~4GB | 量化推理模型 |
| GRPO 训练 (4-bit) | ~8GB | 训练时占用 |
| LoRA Adapter | ~100MB | Adapter 权重 |

**推荐配置**：
- 24GB GPU: 使用 4-bit 量化 + 显存清理 ✅
- 16GB GPU: 使用 4-bit 量化 + 减小 batch_size ⚠️
- 12GB GPU: 不推荐，显存不足 ❌

---

## 常见问题与解决方案

### 1. vLLM 服务未安装

**症状**：
```
ModuleNotFoundError: No module named 'vllm'
```

**原因**：
配置文件使用了 vLLM backend，但环境中未安装 vLLM。

**解决方案**：
- 方案 1: 安装 vLLM
  ```bash
  pip install vllm
  ```
- 方案 2: 改用本地 backend（推荐）
  ```json
  {
    "generator_backend": "hf_local_base",
    "solver_backend": "hf_local_adapter"
  }
  ```

### 2. 模型路径错误

**症状**：
```
OSError: /root/models/Qwen2.5-VL-7B-Instruct does not appear to be a valid model
```

**解决方案**：
```bash
# 检查模型路径
ls -lh /root/models/Qwen2.5-VL-7B-Instruct/

# 应该包含这些文件：
# - config.json
# - model.safetensors (或 pytorch_model.bin)
# - tokenizer.json
# - tokenizer_config.json
```

### 3. GRPO 训练 num_updates=0

**症状**：
```
GRPO: loss=0.000, updates=0
```

**原因**：
- 所有样本的 advantage <= 0 被过滤
- 或者 output 字段访问错误

**解决方案**：
已修复，确保：
1. `solver_sample_temperature >= 1.0`（增加输出多样性）
2. `verifier.failure_rate >= 0.3`（增加任务难度）
3. 从 `trace[0]["output"]` 提取 output（不是顶层 `output`）

### 4. 实验读取错误的配置文件

**症状**：
```
Loading config from /root/flowcurriculum-r0/configs/flowcurriculum_complete_test.json
```
但你指定的是 `baseline_mini.json`

**原因**：
脚本默认配置文件路径硬编码。

**解决方案**：
检查 `scripts/run_flowcurriculum_complete.py`：
```python
# 确保使用命令行参数
parser.add_argument("--config", required=True)
config_path = args.config
```

### 5. Adapter 未生成

**症状**：
```
adapter_path: null
```

**原因**：
- GRPO 训练失败
- 或训练样本数为 0

**解决方案**：
检查日志：
```bash
grep "DEBUG GRPO" logs/baseline_500.log
# 应该看到：built XX training rows
```

如果 `built 0 training rows`，检查：
1. `solver_samples_per_task >= 2`
2. `solver_sample_temperature >= 1.0`
3. Verifier 是否太严格

---

## 配置参数详解

### 核心参数

```json
{
  "run_name": "baseline_500",           // 实验名称
  "num_rounds": 10,                     // 训练轮数
  "tasks_per_round": 50,                // 每轮任务数
  "warmup_rounds": 2,                   // 预热轮数（不使用 curriculum）
  
  "generator_backend": "hf_local_base", // Generator backend
  "solver_backend": "hf_local_adapter", // Solver backend
  "local_model_path": "/path/to/model", // 本地模型路径
  
  "solver_samples_per_task": 3,         // 每个任务采样数（GRPO 用）
  "solver_sample_temperature": 1.2,     // 采样温度（越高越多样）
  
  "use_flow": true,                     // 是否使用 flow matching
  "use_tools": true,                    // 是否使用工具调用
  
  "verifier": {
    "strict": true,                     // 严格验证模式
    "failure_rate": 0.3                 // 随机失败率（增加难度）
  },
  
  "learning_rate": 1e-5,                // GRPO 学习率
  "batch_size": 8,                      // 训练批次大小
  "grpo_epochs": 1,                     // GRPO 训练轮数
  "use_pytorch_grpo": true              // 使用 PyTorch GRPO
}
```

### 关键参数说明

#### 1. `solver_samples_per_task`

**作用**: 每个任务生成多少个样本用于 GRPO 训练

**推荐值**:
- 小规模测试: 2-3
- 全量实验: 3-5

**注意**: 
- 太小（1）：无法计算 group-relative advantage
- 太大（>5）：推理时间过长

#### 2. `solver_sample_temperature`

**作用**: 控制 solver 输出的多样性

**推荐值**:
- 低多样性: 0.7
- 中等多样性: 1.0
- 高多样性: 1.2-1.5

**注意**:
- 太低（<0.5）：所有样本相似，GRPO 无训练信号
- 太高（>2.0）：输出质量下降

#### 3. `verifier.failure_rate`

**作用**: 随机失败率，模拟任务难度

**推荐值**:
- 简单任务: 0.0-0.1
- 中等难度: 0.2-0.3
- 困难任务: 0.4-0.5

**注意**:
- 0.0：所有任务都通过，无区分度
- >0.5：太多任务失败，训练信号不足

#### 4. `warmup_rounds`

**作用**: 前 N 轮不使用 curriculum，纯随机采样

**推荐值**:
- baseline: 10（全程不用 curriculum）
- no_flow / full_system: 1-2

**注意**:
- baseline 应该设置为 `num_rounds`（全程 warmup）
- 其他实验设置为 1-2 轮即可

---

## 性能优化建议

### 1. 加速推理

```json
{
  "generator_temperature": 0.7,  // 降低温度加速
  "solver_temperature": 0.0,     // 贪心解码最快
  "batch_size": 16               // 增大批次（如果显存足够）
}
```

### 2. 减少显存占用

```json
{
  "batch_size": 1,               // 减小批次
  "solver_samples_per_task": 2,  // 减少采样数
  "grpo_epochs": 1               // 减少训练轮数
}
```

### 3. 加速训练

```python
# 在 pytorch_grpo.py 中
TrainingArguments(
    bf16=True,                    # 使用 BF16 混合精度
    gradient_accumulation_steps=4, # 梯度累积
    dataloader_num_workers=4      # 多进程加载数据
)
```

### 4. 并行实验（多 GPU）

```bash
# GPU 0: baseline
CUDA_VISIBLE_DEVICES=0 python scripts/run_flowcurriculum_complete.py \
    --config configs/baseline_500.json &

# GPU 1: no_flow
CUDA_VISIBLE_DEVICES=1 python scripts/run_flowcurriculum_complete.py \
    --config configs/no_flow_500.json &

# GPU 2: full_system
CUDA_VISIBLE_DEVICES=2 python scripts/run_flowcurriculum_complete.py \
    --config configs/full_system_500.json &
```

---

## 调试技巧

### 1. 查看 GPU 使用情况

```bash
# 实时监控
watch -n 1 nvidia-smi

# 查看显存占用
nvidia-smi --query-gpu=memory.used,memory.total --format=csv
```

### 2. 查看训练日志

```bash
# 查看 GRPO 训练信息
grep "GRPO" logs/baseline_500.log

# 查看每轮结果
grep "Round" logs/baseline_500.log

# 查看错误
grep -i "error\|traceback" logs/baseline_500.log
```

### 3. 验证 Adapter 生成

```bash
# 查看 adapter 文件
ls -lh runs/baseline_500/checkpoints/latest_adapter/

# 应该包含：
# - adapter_model.safetensors (~91MB)
# - adapter_config.json
# - adapter_metadata.json
```

### 4. 检查实验结果

```bash
# 查看总体指标
jq '{acceptance_rate, total_tasks, accepted_tasks}' \
    runs/baseline_500/experiment_results.json

# 查看每轮指标
jq '.round_metrics[] | {round_id, acceptance_rate, grpo_updates: .grpo.num_updates}' \
    runs/baseline_500/experiment_results.json
```

---

## 配置模板

### 小规模测试（3 轮 × 5 任务）

```json
{
  "run_name": "test_mini",
  "num_rounds": 3,
  "tasks_per_round": 5,
  "warmup_rounds": 1,
  "solver_samples_per_task": 3,
  "solver_sample_temperature": 1.2,
  "batch_size": 1,
  "verifier": {
    "strict": true,
    "failure_rate": 0.3
  }
}
```

### 全量实验（10 轮 × 50 任务）

```json
{
  "run_name": "baseline_500",
  "num_rounds": 10,
  "tasks_per_round": 50,
  "warmup_rounds": 10,
  "solver_samples_per_task": 3,
  "solver_sample_temperature": 1.2,
  "batch_size": 8,
  "verifier": {
    "strict": true,
    "failure_rate": 0.3
  }
}
```

---

## 故障排查清单

遇到问题时，按以下顺序检查：

- [ ] GPU 显存是否足够（`nvidia-smi`）
- [ ] 模型路径是否正确（`ls $local_model_path`）
- [ ] Backend 配置是否匹配（本地 vs vLLM）
- [ ] 配置文件是否正确加载（查看日志第一行）
- [ ] GRPO 是否生成训练样本（`grep "built.*training rows"`）
- [ ] Adapter 是否成功保存（`ls runs/*/checkpoints/latest_adapter/`）
- [ ] 实验结果是否生成（`ls runs/*/experiment_results.json`）

---

## 相关文档

- [README.md](../README.md): 项目概览
- [RUN_GUIDE.md](RUN_GUIDE.md): 运行指南
- [FINAL.md](../FINAL.md): 最终总结文档
- [实验指令.md](../实验指令.md): 详细实验指令

---

**维护者**: Claude Sonnet 4.6  
**最后更新**: 2026-04-28
