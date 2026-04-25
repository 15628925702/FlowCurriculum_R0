# 2026-04-26 Phase 1 baseline/buffer/schema 增量

## 本次目标

把 smoke scaffold 扩展为可多轮运行、可积累数据、可查询的 baseline 基础。

## 本次实际做了什么

- `configs/smoke.json` 增加 `rounds` 和 `reset_buffer`
- baseline 支持随轮次变化的 synthetic success pattern
- baseline 增加多步任务，用于测试 call depth
- `TaskBuffer` 增加 clear、按 round/domain/source/success/error_type 查询
- `TaskBuffer` 增加 accepted/rejected 切片和 summary
- baseline 和 flow curriculum 脚本支持多轮，并写出 `runs/smoke/*.json`
- `DATA_SCHEMAS.md` 与当前代码 schema 对齐
- 增加 baseline/blueprint 模块规格
- 测试扩展到 7 个

## 验证结果

- `pytest -q`：7 passed
- `PYTHONPATH=src python scripts/run_baseline.py --config configs/smoke.json`：通过
- `PYTHONPATH=src python scripts/run_flow_curriculum.py --config configs/smoke.json`：通过

## 当前结果

Phase 1 的 baseline/buffer/schema 部分可用。下一步可以开始 scorer feature/label 数据管线。

## 下一步

- 定义 `DifficultyFeatureRecord`
- 定义 `DifficultyLabelRecord`
- 实现 scorer feature builder
- 实现 delayed learning gain label builder
- 增加 scorer 数据导出脚本
