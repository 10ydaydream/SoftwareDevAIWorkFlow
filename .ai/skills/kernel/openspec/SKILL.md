---
name: openspec
description: Generate a feature specification (proposal, design, specs, tasks) from a clarified requirement, making the spec the single source of truth for all downstream work.
role: product
---

# OpenSpec 规格生成（通用）

把已澄清的需求转化为结构化规格，作为后续设计、任务、代码、测试的真相来源。

## 何时使用

- 需求已明确（或由 `requirement-analysis` 产出需求文档后）。
- 需要一份版本化、可被人类与 AI 共同阅读的规格。

## 工作流

按 `.ai/openspec/template/` 产出工件：

1. `context.md`：背景、动机、约束。
2. `proposal.md`：Goal / Problem / Scope / Non Goals。
3. `design.md`：Architecture / Data Flow / Module Changes / API Design。
4. `api.md`：对外接口契约（如适用）。
5. `data-model.md`：数据模型 / schema 变更（如适用）。
6. `specs.md`：Given / When / Then 验收场景。
7. `test-plan.md`：测试策略与覆盖目标。
8. `tasks.md`：原子任务 + 依赖 + 验收标准。
9. `review.md`：架构 / 测试结论与最终状态（后续填写）。

规格一旦定稿即成为"完成"的定义；实现不得偏离规格，确需变更先回规格。

## 输入

- 需求文档（来自 `requirement-analysis`）或已澄清的需求。

## 输出

- `.ai/openspec/<feature>/` 下的一组规格文件（或项目约定的 `.ai/specs/<feature>/`）。

## 硬约束

- 不编造接口 / 字段 / 路由；与 `AGENTS.md` + references 核对现有契约。
- 设计（怎么做）与需求（做什么）分离，便于只改一方。
- 每条验收标准都要能在 `tasks.md` / `test-plan.md` 找到落点。

## 相关技能

- `requirement-analysis`：上游，产出需求。
- `task-breakdown`：下游，把 tasks.md 拆得更细。
- `implementation`：消费 design / tasks 做实现。
