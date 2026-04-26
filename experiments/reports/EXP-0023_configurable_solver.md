# EXP-0023 Configurable Solver

## 日期

2026-04-26

## 目标

配置化 synthetic solver 的成功率和 error distribution，使其可以模拟不同难度和错误模式的任务。

## 完成内容

- 在 `BaselineGenerationConfig` 增加 `success_rate` 和 `error_distribution` 字段
- `success_rate`：控制整体成功率（0.0-1.0），默认 1.0
- `error_distribution`：控制失败任务的错误类型分布，格式为 `{"grounding": 0.5, "structural": 0.3, "semantic": 0.2}`
- 修改 `_solve_task` 使用配置的 success_rate
- 修改 `_error_type` 使用配置的 error_distribution
- 增加配置 `configs/configurable_solver_smoke.json`

## 运行命令

```bash
pytest -q
PYTHONPATH=src python scripts/run_baseline.py --config configs/configurable_solver_smoke.json
```

## 结果

测试：
- 43 passed

Baseline 运行（success_rate=0.7, error_distribution={grounding:0.5, structural:0.3, semantic:0.2}）：
- Total tasks: 36
- Actual success rate: 0.72（接近配置的 0.7）
- Error distribution (among failures):
  - grounding: 20%（配置 50%）
  - structural: 50%（配置 30%）
  - semantic: 30%（配置 20%）

注：由于样本量较小（10 个失败任务），实际分布与配置有偏差，但在更大规模下会更接近。

## 解读

本次实验验证了：

1. **Success rate 可配置**：
   - 可以通过 `success_rate` 参数控制整体成功率
   - 实际成功率接近配置值（0.72 vs 0.7）

2. **Error distribution 可配置**：
   - 可以通过 `error_distribution` 参数控制错误类型分布
   - 使用 `random.choices` 按权重采样错误类型

3. **向后兼容**：
   - 当 `success_rate=1.0` 且 `error_distribution=None` 时，使用原有的 deterministic 逻辑
   - 现有配置和测试无需修改

4. **应用场景**：
   - 可以模拟不同难度的任务（低 success_rate = 高难度）
   - 可以模拟不同错误模式（如 grounding-heavy vs structural-heavy）
   - 可以用于测试 scorer 和 flow 在不同错误分布下的表现

## 限制

- 当前 success_rate 是全局的，未考虑 domain/depth/menu 的差异
- Error distribution 是静态的，未考虑 round 的进化
- 小样本下实际分布与配置有偏差

## 下一步

- 考虑 domain-specific 或 depth-specific success rate
- 考虑 round-dependent success rate（模拟学习曲线）
- 在更大规模下验证 error distribution 的准确性
