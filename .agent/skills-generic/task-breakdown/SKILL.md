---
name: task-breakdown
description: Break a feature or spec into small, independently verifiable tasks with clear dependencies, acceptance criteria, and test requirements before implementation.
role: architecture
---

# 任务拆分（通用）

把 feature / 规格拆为小任务，便于并行、可验证、可回溯。

## 何时使用

- `openspec` 或 `requirement-analysis` 产出规格后。
- 大任务、跨模块 / 跨服务任务需要拆分派发时。

## 工作流

1. 通读规格，识别可独立交付的垂直切片（而非按技术层横切）。
2. 每个任务写清：描述、依赖、验收标准、测试要求、建议角色 / 技能。
3. 标注依赖顺序，避免隐式耦合。
4. 尽量让每个任务可独立验证（自带验收标准与测试）。
5. 输出任务清单（可映射到 `specs.md` 的验收场景）。

## 输入

- 规格文件（proposal / design / tasks / specs）。

## 输出

- 任务清单：小任务 + 依赖 + 验收标准 + 测试要求 + 角色归属。

## 硬约束

- 任务粒度足够小，单任务可独立验证。
- 不跳过规格直接拆代码；规格缺失先回到 `requirement-analysis` / `openspec`。
- 跨模块 / 跨服务的依赖必须显式标注。

## 相关技能

- `implementation`：消费任务做实现。
- `review`：完成后做工程评审。
