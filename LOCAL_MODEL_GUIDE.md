# 使用本地模型运行 FlowCurriculum-R0

## 快速开始

### 1. 下载 Qwen 模型

```bash
# 使用 Qwen2.5-7B-Instruct（推荐）
huggingface-cli download Qwen/Qwen2.5-7B-Instruct --local-dir models/qwen2.5-7b

# 或使用更小的模型（更快但效果稍差）
huggingface-cli download Qwen/Qwen2.5-3B-Instruct --local-dir models/qwen2.5-3b
```

### 2. 设置环境变量

```bash
export LOCAL_MODEL_PATH=/root/flowcurriculum-r0/models/qwen2.5-7b
```

### 3. 运行实验

```bash
cd /root/flowcurriculum-r0
PYTHONPATH=src python scripts/run_large_scale_experiment.py \
  --config configs/large_scale_experiment.json \
  --output runs/large_scale_local
```

**完全免费，无需 API key！**

---

## 支持的模型

系统支持任何 HuggingFace transformers 兼容的模型：

### 推荐模型

| 模型 | 大小 | 显存需求 | 速度 | 质量 |
|------|------|----------|------|------|
| Qwen2.5-7B-Instruct | 7B | ~14GB | 中 | 高 |
| Qwen2.5-3B-Instruct | 3B | ~6GB | 快 | 中 |
| Qwen2.5-14B-Instruct | 14B | ~28GB | 慢 | 很高 |
| Llama-3.1-8B-Instruct | 8B | ~16GB | 中 | 高 |

### 选择建议

- **有 GPU（16GB+）**: Qwen2.5-7B-Instruct
- **GPU 显存不足**: Qwen2.5-3B-Instruct
- **只有 CPU**: 使用量化模型或 placeholder 模式
- **追求最佳质量**: Qwen2.5-14B-Instruct（需 24GB+ 显存）

---

## 安装依赖

```bash
pip install transformers torch accelerate
```

如果有 GPU：
```bash
pip install transformers torch accelerate bitsandbytes
```

---

## 配置选项

### 使用本地模型
```bash
export LOCAL_MODEL_PATH=/path/to/model
```

### 使用 OpenAI API
```bash
export OPENAI_API_KEY=sk-...
unset LOCAL_MODEL_PATH
```

### 使用 Placeholder（测试）
```bash
unset LOCAL_MODEL_PATH
unset OPENAI_API_KEY
```

---

## 性能对比

### 成本
- **OpenAI GPT-3.5**: $0.75 (500 tasks)
- **本地 Qwen**: $0 (免费)

### 质量（任务生成质量）
- **GPT-4**: ★★★★★
- **GPT-3.5**: ★★★★☆
- **Qwen2.5-7B**: ★★★★☆
- **Qwen2.5-3B**: ★★★☆☆

### 速度（500 tasks）
- **GPT-3.5 API**: ~30 分钟
- **Qwen2.5-7B (GPU)**: ~1-2 小时
- **Qwen2.5-3B (GPU)**: ~30-45 分钟

---

## 完整示例

### 下载并运行 Qwen2.5-7B

```bash
# 1. 安装依赖
pip install transformers torch accelerate

# 2. 下载模型（约 14GB）
huggingface-cli download Qwen/Qwen2.5-7B-Instruct \
  --local-dir /root/flowcurriculum-r0/models/qwen2.5-7b

# 3. 设置环境变量
export LOCAL_MODEL_PATH=/root/flowcurriculum-r0/models/qwen2.5-7b

# 4. 运行小规模测试（10 tasks）
cd /root/flowcurriculum-r0
PYTHONPATH=src python scripts/run_large_scale_experiment.py \
  --config configs/validation_experiment.json \
  --output runs/validation_local

# 5. 如果测试成功，运行大规模实验（500 tasks）
PYTHONPATH=src python scripts/run_large_scale_experiment.py \
  --config configs/large_scale_experiment.json \
  --output runs/large_scale_local
```

---

## 故障排除

### 显存不足（OOM）

**方案 1**: 使用更小的模型
```bash
export LOCAL_MODEL_PATH=/path/to/qwen2.5-3b
```

**方案 2**: 使用量化（需要 bitsandbytes）
```python
# 修改 llm_api.py 中的 _call_local_model:
model = AutoModelForCausalLM.from_pretrained(
    model_path,
    load_in_8bit=True,  # 8-bit 量化
    device_map="auto"
)
```

**方案 3**: 使用 CPU（很慢）
```python
model = AutoModelForCausalLM.from_pretrained(
    model_path,
    torch_dtype=torch.float32,
    device_map="cpu"
)
```

### 模型下载慢

使用镜像：
```bash
export HF_ENDPOINT=https://hf-mirror.com
huggingface-cli download Qwen/Qwen2.5-7B-Instruct --local-dir models/qwen2.5-7b
```

### 模型输出格式不对

Qwen 模型通常输出质量很好，但如果遇到问题，可以在 prompt 中添加更明确的指令。

---

## 优势总结

✓ **完全免费** - 无 API 成本  
✓ **数据隐私** - 数据不离开本地  
✓ **无限制** - 无 rate limit  
✓ **可定制** - 可以 fine-tune 模型  

---

## 推荐流程

1. **先用 Placeholder 测试** - 验证代码流程（0 成本）
2. **用小模型验证** - Qwen2.5-3B 跑 10 tasks（低成本）
3. **选择最终方案**:
   - 有 GPU → 本地 Qwen2.5-7B（免费）
   - 无 GPU → OpenAI GPT-3.5（$0.75）
   - 追求质量 → OpenAI GPT-4（$15）

---

**结论**: 本地模型完全可行，推荐使用 Qwen2.5-7B-Instruct！
