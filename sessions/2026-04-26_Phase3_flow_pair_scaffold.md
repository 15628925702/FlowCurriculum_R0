# 2026-04-26 Phase 3 flow pair scaffold

## 本次目标

把 source/frontier pool 转成 flow training 前置数据：latent pairs。

## 本次实际做了什么

- 增加 `LatentPairRecord`
- `TaskBuffer` 支持 latent pair 读写
- 实现 `nearest_pairing`
- 增加 `scripts/export_flow_pairs.py`
- 增加 `configs/flow_pair_smoke.json`
- 增加 `specs/modules/flow.md`
- 增加 `EXP-0004_flow_pair_export.md`
- 增加 flow pairing 测试

## 验证结果

- `pytest -q`：16 passed
- flow pair export 输出：
- `blueprints`: 9
- `source_pool`: 3
- `frontier_pool`: 2
- `pairs`: 3

## 当前结果

flow pair scaffold 可运行。当前 pairing 是 nearest pairing，不是 OT pairing。

## 下一步

- 定义 `FlowTrainingRecord`
- 从 latent pairs 构造 flow matching 样本
- 实现 first flow trainer scaffold
