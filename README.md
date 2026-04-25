# FlowCurriculum-R0 Project Workspace

这个目录是 `FlowCurriculum-R0` 项目的长期工作区。

目标不是只放代码，而是同时满足下面几件事：

- 项目持续推进时始终有统一记录
- 任意时刻都能知道当前做到哪里
- 开新对话时能快速交接上下文
- 代码、实验、决策、风险、计划彼此不脱节

---

## 目录总览

```text
flowcurriculum-r0/
├── README.md
├── docs/
├── management/
├── sessions/
├── experiments/
├── specs/
├── src/
├── configs/
├── scripts/
├── tests/
├── data/
├── runs/
└── artifacts/
```

---

## 开发时必须优先看的文件

每次开始工作前，先看这几个文件：

1. `management/PROJECT_STATUS.md`
2. `management/NEXT_ACTIONS.md`
3. `management/RISKS_AND_BLOCKERS.md`
4. `sessions/HANDOFF.md`

如果是新开对话，先把上面四个文件给模型看，基本就能快速接上。

---

## 文档使用规则

### 一类：项目总控文档

放在 `management/` 下，负责管方向、状态、计划、风险、决策。

### 二类：设计与规范文档

放在 `docs/` 和 `specs/` 下，负责解释“这个项目是什么、模块怎么设计、数据怎么定义”。

### 三类：过程记录文档

放在 `sessions/` 和 `experiments/` 下，负责记录“这次做了什么、实验结果怎样、下一步怎么办”。

### 四类：代码与运行产物

放在 `src/`、`configs/`、`scripts/`、`tests/`、`runs/`、`artifacts/` 下。

---

## 最重要的纪律

### 1. 每次开发结束前，至少更新这 3 个文件

- `management/PROJECT_STATUS.md`
- `management/NEXT_ACTIONS.md`
- `sessions/HANDOFF.md`

### 2. 每次做实验后，至少补这 2 个文件

- `experiments/EXPERIMENT_INDEX.md`
- 新建一份 `experiments/reports/实验名.md`

### 3. 每次有方向变化或关键取舍，必须记决策

- 记录到 `management/DECISIONS.md`

### 4. 不要把重要背景只留在对话里

只要会影响后续推进，就必须落到文件里。

---

## 最短启动流程

如果你下一次回来继续开发，最稳的顺序是：

1. 看 `management/PROJECT_STATUS.md`
2. 看 `management/NEXT_ACTIONS.md`
3. 看 `sessions/HANDOFF.md`
4. 进入当前阶段对应的 `specs/` 或 `docs/`
5. 再开始写代码或做实验

---

## 当前项目主题

围绕 `FlowCurriculum-R0` 做：

- `Tool-R0` 风格零数据自演化工具学习
- `richer difficulty feedback`
- `task blueprint`
- `frontier-conditioned flow matching`
- 课程生成机制替代原始高成本 probing + band-pass reward 机制

---

## 你后面开发时的建议节奏

建议始终按这个循环推进：

1. 明确目标
2. 写进文档
3. 做实现
4. 跑实验
5. 记结果
6. 更新状态
7. 决定下一步

不要跳过“写进文档”和“更新状态”。
