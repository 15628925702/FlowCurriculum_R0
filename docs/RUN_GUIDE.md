# 运行指南

## 本地 Qwen 服务

推荐使用本地 vLLM Qwen 服务运行当前实验。

```bash
export LOCAL_MODEL_PATH=/root/models/Qwen2.5-VL-7B-Instruct
export LOCAL_MODEL_BASE_URL=http://127.0.0.1:8000/v1
```

## 完整主循环 smoke

```bash
cd /root/flowcurriculum-r0
export LOCAL_MODEL_PATH=/root/models/Qwen2.5-VL-7B-Instruct
PYTHONPATH=src python scripts/run_flowcurriculum_complete.py
```

## 大规模实验入口

```bash
cd /root/flowcurriculum-r0
export LOCAL_MODEL_PATH=/root/models/Qwen2.5-VL-7B-Instruct
PYTHONPATH=src python scripts/run_large_scale_experiment.py \
  --config configs/full_system_500.json \
  --output runs/full_system_500
```

## 建议先看的文档

- [docs/API_INTEGRATION.md](/root/flowcurriculum-r0/docs/API_INTEGRATION.md)
- [management/PROJECT_STATUS.md](/root/flowcurriculum-r0/management/PROJECT_STATUS.md)
- [management/NEXT_ACTIONS.md](/root/flowcurriculum-r0/management/NEXT_ACTIONS.md)
