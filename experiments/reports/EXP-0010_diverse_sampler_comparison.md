# EXP-0010 Diverse Sampler Comparison

## 日期

2026-04-26

## 目标

验证三件事：

- baseline task generation 能通过配置扩大 domain / tool menu / difficulty 分布
- frontier pool 能产生跨 domain / call depth 的 candidate diversity
- sampler comparison 能解释 `frontier_replay` 与 `flow_guided` 的差异来源

## 配置

`configs/sampler_compare_diverse.json`

关键配置：

- domains：`travel`, `finance`, `calendar`, `shopping`, `logistics`, `research`
- tool menu：`search`, `calculate`, `lookup`, `filter`, `rank`, `summarize`
- `menu_size`: 5
- `max_call_depth`: 3
- `constraint_density`: 1.5
- `ambiguity_every`: 4
- `frontier_replay_diversify_by`: `domain`

## 运行命令

```bash
PYTHONPATH=src python scripts/compare_samplers.py --config configs/sampler_compare_diverse.json
```

## 结果

输入规模：

- rounds：4
- tasks：72
- source pool：32
- frontier pool：32

pool diversity：

- source domains：`finance`, `research`, `shopping`
- frontier domains：`calendar`, `logistics`, `travel`
- source/frontier call depths：`1`, `3`
- frontier coverage entropy：约 1.082

`frontier_replay`：

- sample domains：`calendar` x3, `logistics` x3, `travel` x2
- call depth distribution：`1` x6, `3` x2
- coverage entropy：约 1.082
- frontier alignment：1.0
- mean guidance shift：约 10.4559

`flow_guided`：

- sample domains：`travel` x8
- call depth distribution：`3` x8
- coverage entropy：-0.0
- frontier alignment：1.0
- mean guidance shift：约 2.2455

comparison explanation：

- `primary_difference`: `domain_mix`
- `coverage_entropy_delta`: 约 -1.082
- `mean_guidance_shift_delta`: 约 -8.2104
- domain delta：`calendar -3`, `logistics -3`, `travel +6`
- call depth delta：`1 -6`, `3 +6`

## 解读

本次结果说明 candidate diversity scaffold 已经开始生效：frontier pool 不再只有单一 calendar bucket，comparison report 也能定位 replay 与 flow-guided 的差异主要来自 domain mix 和 call depth mix。

这不是算法结论。当前 learned scorer 和 linear velocity checkpoint 仍来自 smoke distribution，flow-guided 在 richer distribution 下集中到 `travel/depth=3`，更像是 checkpoint/domain mismatch 与 nearest frontier matching 的诊断信号。

## 下一步

- 增加更严格的 flow eval protocol
- 用 richer baseline distribution 重新导出 scorer/flow 数据并评估 checkpoint mismatch
- 将 sampler comparison 从单次 smoke 升级为固定 protocol，记录多个 split / seed / config slice
