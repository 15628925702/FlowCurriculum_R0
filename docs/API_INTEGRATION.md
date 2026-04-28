# API Integration Guide

## Supported Runtime Modes

The repository currently supports two practical inference paths:

1. OpenAI-compatible remote API
2. Local OpenAI-compatible vLLM service for Qwen

## Local Qwen via vLLM

Recommended for current experiments.

### Environment

```bash
export LOCAL_MODEL_PATH=/root/models/Qwen2.5-VL-7B-Instruct
export LOCAL_MODEL_BASE_URL=http://127.0.0.1:8000/v1
```

### Runtime behavior

`LLMGenerator` and `LLMSolver` automatically call the local OpenAI-compatible endpoint when `LOCAL_MODEL_PATH` is set.

## OpenAI API

### Setup

```bash
pip install openai
export OPENAI_API_KEY="your-api-key-here"
```

If `LOCAL_MODEL_PATH` is unset and `OPENAI_API_KEY` is present, the runtime uses OpenAI API calls.

## Fallback behavior

If neither local model service nor OpenAI API is available, the system falls back to internal placeholder responses. That fallback is kept for tests and smoke resilience, but it should not be used for final experiment claims.

## Notes

- Keep local model inference and training checkpoints separate from the base model files.
- For planned solver fine-tuning, prefer adapter/LoRA outputs rather than mutating base Qwen weights in place.
- `gpt-3.5-turbo`: Fastest, cheapest

### Error Handling

- Missing API key → placeholder mode
- Missing openai package → placeholder mode
- API call failure → placeholder mode with warning

### Cost Estimation

For 3 rounds × 10 tasks:
- Generator: 30 calls × ~100 tokens = ~3,000 tokens
- Solver: 30 calls × ~200 tokens = ~6,000 tokens
- Total: ~9,000 tokens ≈ $0.27 (gpt-4) or $0.01 (gpt-3.5-turbo)

## Anthropic API Integration

To add Anthropic support, create `src/flowcurriculum_r0/baseline/anthropic_api.py`:

```python
def call_anthropic_api(prompt, model="claude-3-sonnet-20240229", ...):
    import anthropic
    client = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))
    response = client.messages.create(...)
    return response.content[0].text
```

Then update `llm_api.py` to support both providers.
