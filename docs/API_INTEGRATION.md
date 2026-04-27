# API Integration Guide

## OpenAI API Integration

### Setup

1. Install OpenAI package:
```bash
pip install openai
```

2. Set API key:
```bash
export OPENAI_API_KEY="your-api-key-here"
```

### Usage

The system automatically uses OpenAI API when available, falls back to placeholder otherwise.

```python
from flowcurriculum_r0.baseline.llm_generator import LLMGenerator
from flowcurriculum_r0.baseline.llm_solver import LLMSolver

# Generator
generator = LLMGenerator(model="gpt-4", temperature=0.7)
task = generator.generate_task(domain="restaurant")

# Solver
solver = LLMSolver(model="gpt-4", temperature=0.0)
result = solver.solve_task(task["prompt"])
```

### Configuration

Edit `configs/tool_r0_baseline.json`:

```json
{
  "generator_model": "gpt-4",
  "generator_temperature": 0.7,
  "solver_model": "gpt-4",
  "solver_temperature": 0.0
}
```

### Supported Models

- `gpt-4`: Most capable
- `gpt-4-turbo`: Faster, cheaper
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
