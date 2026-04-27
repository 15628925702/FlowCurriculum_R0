# 使用本地 Qwen 服务运行 FlowCurriculum-R0

## 方法：使用 vLLM 服务器（推荐，与 DermAgent 相同）

### 1. 安装 vLLM

```bash
pip install vllm
```

### 2. 启动 Qwen 服务

```bash
# 方式 1: 使用脚本（推荐）
cd /root/flowcurriculum-r0
export MODEL_PATH=/root/models/Qwen2.5-VL-7B-Instruct
bash scripts/start_qwen_server.sh

# 方式 2: 手动启动
python -m vllm.entrypoints.openai.api_server \
    --model /root/models/Qwen2.5-VL-7B-Instruct \
    --host 127.0.0.1 \
    --port 8000 \
    --api-key EMPTY
```

服务启动后会监听 `http://127.0.0.1:8000/v1`

### 3. 测试服务

```bash
# 检查服务是否就绪
curl http://127.0.0.1:8000/v1/models

# 测试生成
curl http://127.0.0.1:8000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer EMPTY" \
  -d '{
    "model": "Qwen2.5-VL-7B-Instruct",
    "messages": [{"role": "user", "content": "Hello"}],
    "max_tokens": 50
  }'
```

### 4. 运行 FlowCurriculum 实验

```bash
# 设置环境变量
export LOCAL_MODEL_PATH=/root/models/Qwen2.5-VL-7B-Instruct
export LOCAL_MODEL_BASE_URL=http://127.0.0.1:8000/v1
export LOCAL_MODEL_API_KEY=EMPTY

# 运行实验
cd /root/flowcurriculum-r0
PYTHONPATH=src python scripts/run_large_scale_experiment.py \
  --config configs/large_scale_experiment.json \
  --output runs/large_scale_local
```

---

## 优势

✓ **与 DermAgent 相同的架构** - 使用 vLLM 服务器  
✓ **高性能** - vLLM 优化了推理速度  
✓ **OpenAI 兼容** - 无需修改代码  
✓ **支持并发** - 可以同时处理多个请求  
✓ **完全免费** - 无 API 成本  

---

## 配置说明

### 环境变量

| 变量 | 默认值 | 说明 |
|------|--------|------|
| `LOCAL_MODEL_PATH` | - | 模型路径（触发本地模式） |
| `LOCAL_MODEL_BASE_URL` | `http://127.0.0.1:8000/v1` | vLLM 服务地址 |
| `LOCAL_MODEL_API_KEY` | `EMPTY` | API key（本地服务用 EMPTY） |

### 优先级

1. 如果设置了 `LOCAL_MODEL_PATH` → 使用本地 vLLM 服务
2. 否则如果设置了 `OPENAI_API_KEY` → 使用 OpenAI API
3. 否则 → 使用 placeholder 模式

---

## 与 DermAgent 对比

| 项目 | 启动方式 | 调用方式 |
|------|----------|----------|
| DermAgent | `start_skinvl_server.sh` | OpenAI-compatible API |
| FlowCurriculum-R0 | `start_qwen_server.sh` | OpenAI-compatible API |

**完全相同的架构！**

---

## 故障排除

### 端口被占用

```bash
# 查看占用端口的进程
lsof -i :8000

# 杀死进程
kill -9 <PID>

# 或使用其他端口
export PORT=8001
bash scripts/start_qwen_server.sh
export LOCAL_MODEL_BASE_URL=http://127.0.0.1:8001/v1
```

### 显存不足

使用更小的模型或量化：

```bash
# 使用 Qwen2.5-3B
export MODEL_PATH=/root/models/Qwen2.5-3B-Instruct

# 或使用量化（需要 vLLM 支持）
python -m vllm.entrypoints.openai.api_server \
    --model /root/models/Qwen2.5-7B-Instruct \
    --quantization awq \
    --port 8000
```

### 服务启动慢

vLLM 首次加载模型需要 1-2 分钟，请耐心等待。

---

## 完整示例

```bash
# 1. 启动服务（终端 1）
cd /root/flowcurriculum-r0
export MODEL_PATH=/root/models/Qwen2.5-VL-7B-Instruct
bash scripts/start_qwen_server.sh

# 2. 运行实验（终端 2）
cd /root/flowcurriculum-r0
export LOCAL_MODEL_PATH=/root/models/Qwen2.5-VL-7B-Instruct
PYTHONPATH=src python scripts/run_large_scale_experiment.py \
  --config configs/validation_experiment.json \
  --output runs/validation_local

# 3. 查看结果
cat runs/validation_local/experiment_results.json
```

---

**总结**: 使用 vLLM 服务器，与 DermAgent 完全相同的方式！
