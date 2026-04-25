# 当前交接说明

最后更新时间：2026-04-26

## 当前处于什么阶段

项目已经完成第一版代码骨架，可以运行 smoke 测试。当前处于从 Phase 0 进入 Phase 1 的节点。

## 现在最重要的事情

1. 扩展 baseline loop 支持多轮运行
2. 完善数据结构规范
3. 增加 buffer 查询能力
4. 建立第一份正式实验报告

## 最近已经做了什么

- 建立项目根目录
- 建立文档、管理、实验、交接、模板结构
- 写好项目总控文档
- 明确项目主题和边界
- 初始化 git 仓库并切到 `main`
- 建立 Python 包骨架
- 实现核心 schema、JSONL buffer、baseline loop、blueprint extractor、heuristic scorer、frontier sampler、summary prompt verbalizer
- 添加 `configs/smoke.json`
- 添加 `scripts/run_baseline.py` 和 `scripts/run_flow_curriculum.py`
- 添加 4 个单元测试并通过

## 接下来最推荐的动作

- 继续做 Phase 1，把 baseline 从 smoke demo 扩成可积累数据的多轮 baseline。

## 当前不要做什么

- 不要直接开始写复杂 verbalizer
- 不要直接开始做大实验
- 不要把当前 heuristic scorer 和 sampler 当成正式算法结论

## 如果要在新对话里继续

先把以下文件给新对话看：

- `README.md`
- `management/PROJECT_STATUS.md`
- `management/NEXT_ACTIONS.md`
- `management/DECISIONS.md`
- `sessions/HANDOFF.md`

## 当前上下文一句话

项目已完成 `Phase 0` 可运行代码骨架，下一步进入 `Phase 1`：多轮 baseline、buffer 深化、schema 文档补全。
