# EXP-0011 Flow Eval Protocol Smoke

## 日期

2026-04-26

## 目标

把 flow eval 从单次 sampler comparison 推进到可重复 protocol：

- 同一脚本运行多个 scenario
- 每个 scenario 保留完整 sampler comparison summary
- 输出跨 scenario aggregate
- 标记低多样性和 flow-guided 多样性下降风险

## 配置

`configs/flow_eval_protocol_smoke.json`

scenarios：

- `base_smoke`：来自 `configs/sampler_compare_smoke.json`
- `diverse_smoke`：来自 `configs/sampler_compare_diverse.json`

## 运行命令

```bash
PYTHONPATH=src python scripts/eval_flow_protocol.py --config configs/flow_eval_protocol_smoke.json
```

## 结果

输出文件：

- `runs/flow_eval_protocol_smoke/flow_eval_protocol_summary.json`

aggregate：

- scenario count：4
- mean frontier alignment delta：0.0
- mean coverage entropy delta：约 -0.5411
- mean guidance shift delta：约 -2.7201
- min frontier pool entropy：-0.0
- max frontier pool entropy：约 1.0822
- primary difference counts：`domain_mix=3`, `same_bucket_mix=1`
- protocol passed：`true`
- violations：`[]`

scenario flags：

- `low_diversity_scenarios`: `base_smoke`
- `flow_entropy_drop_scenarios`: `diverse_smoke`, `diverse_retrained`
- `same_bucket_scenarios`: `base_smoke`

## 解读

本次 protocol 不再只看单次 smoke split，而是把 base smoke、richer diverse smoke、diverse retrained 和 diversity-guarded scenario 放在同一 eval summary 下比较。它能自动暴露两个问题：

- base smoke frontier pool 仍是低多样性，不能作为算法结论。
- diverse smoke 和 diverse retrained 下 flow-guided 当前降低覆盖熵，说明 nearest frontier matching 过于集中。
- diversity-guarded scenario 满足配置的 criteria，protocol 顶层 `passed=true`。

这仍不是正式实验协议；它是 protocol scaffold，用于后续扩展多 split、多 seed、重训 checkpoint 和更完整课程质量指标。

## 下一步

- 用 richer distribution 重新导出 scorer / flow 数据并重训 checkpoint
- 增加多 split / 多 seed scenarios
- 设计更原则化的 diversity-aware matching objective
