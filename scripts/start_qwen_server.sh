#!/usr/bin/env bash
# 启动 Qwen 本地服务（vLLM）

set -euo pipefail

MODEL_PATH="${MODEL_PATH:-/root/models/Qwen2.5-VL-7B-Instruct}"
HOST="${HOST:-127.0.0.1}"
PORT="${PORT:-8000}"
API_KEY="${API_KEY:-EMPTY}"

echo "=========================================="
echo "启动 Qwen vLLM 服务"
echo "=========================================="
echo "模型路径: ${MODEL_PATH}"
echo "服务地址: http://${HOST}:${PORT}/v1"
echo "API Key: ${API_KEY}"
echo ""

# 检查模型是否存在
if [[ ! -d "${MODEL_PATH}" ]]; then
    echo "[错误] 模型目录不存在: ${MODEL_PATH}"
    echo ""
    echo "请先下载模型："
    echo "  huggingface-cli download Qwen/Qwen2.5-7B-Instruct --local-dir ${MODEL_PATH}"
    exit 1
fi

# 检查 vllm 是否安装
if ! python -c "import vllm" 2>/dev/null; then
    echo "[错误] vllm 未安装"
    echo ""
    echo "请安装 vllm："
    echo "  pip install vllm"
    exit 1
fi

# 启动服务
echo "[启动] vLLM 服务..."
python -m vllm.entrypoints.openai.api_server \
    --model "${MODEL_PATH}" \
    --host "${HOST}" \
    --port "${PORT}" \
    --api-key "${API_KEY}" \
    --served-model-name "$(basename ${MODEL_PATH})"
