# 实验索引

## 说明

每次实验都应新增一份报告到 `experiments/reports/`，并在这里登记。

## 当前状态

已完成 smoke scaffold、scorer 数据/训练/评估、flow pair/trainer scaffold、第一版 flow-guided sampler 集成、flow diagnostics smoke、sampler comparison smoke，以及 run metadata smoke。

## 登记格式

| 实验 ID | 日期 | 主题 | 配置 | 结果一句话 | 报告文件 |
|---|---|---|---|---|---|
| EXP-0001 | 2026-04-26 | 第一版 smoke scaffold | `configs/smoke.json` | 端到端 scaffold 可运行，frontier sampler 可输出 prompt 和课程指标 | `experiments/reports/EXP-0001_smoke_scaffold.md` |
| EXP-0002 | 2026-04-26 | scorer 数据导出 smoke | `configs/smoke.json` | 可从多轮 baseline buffer 导出 feature/label JSONL | `experiments/reports/EXP-0002_scorer_data_export.md` |
| EXP-0003 | 2026-04-26 | learned scorer smoke | `configs/scorer_smoke.json` | linear scorer 可训练、可评估、可作为 flow curriculum scorer 服务加载 | `experiments/reports/EXP-0003_learned_scorer_smoke.md` |
| EXP-0004 | 2026-04-26 | flow pair export smoke | `configs/flow_pair_smoke.json` | 可用 learned scorer 构建 source/frontier pools 并导出 latent pairs | `experiments/reports/EXP-0004_flow_pair_export.md` |
| EXP-0005 | 2026-04-26 | flow trainer smoke | `configs/flow_train_smoke.json` | latent pairs 可转成 flow training records，并训练线性速度场 checkpoint | `experiments/reports/EXP-0005_flow_trainer_smoke.md` |
| EXP-0006 | 2026-04-26 | flow-guided sampler smoke | `configs/smoke_learned.json` | 主 curriculum 脚本可加载 flow checkpoint，并输出 flow-guided samples 与 trajectory diagnostics | `experiments/reports/EXP-0006_flow_guided_sampler_smoke.md` |
| EXP-0007 | 2026-04-26 | flow diagnostics smoke | `configs/flow_train_smoke.json` | flow trainer 可输出 train/eval diagnostics，trajectory 可导出为 JSONL | `experiments/reports/EXP-0007_flow_diagnostics_smoke.md` |
| EXP-0008 | 2026-04-26 | sampler comparison smoke | `configs/sampler_compare_smoke.json` | 多步 flow-guided sampler 与 frontier replay 可在同一链路下对比，当前 smoke 指标相同 | `experiments/reports/EXP-0008_sampler_comparison_smoke.md` |
| EXP-0009 | 2026-04-26 | run metadata smoke | 多配置 | 关键 run summary 已包含 config、git commit、dirty 状态和 command metadata | `experiments/reports/EXP-0009_run_metadata_smoke.md` |
