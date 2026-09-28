<!--
本文件来源：AI_Native_Engineering_Workflow_Package.zip / .ai/docs/OpenSpec-Feature-Template.md
定位：单 feature 的 OpenSpec 工件模板。实例化版本见 .ai/openspec/template/。
-->

# OpenSpec Feature Template

Directory:

feature-name/

-   context.md
-   proposal.md
-   design.md
-   api.md
-   data-model.md
-   test-plan.md
-   tasks.md
-   review.md

# proposal.md

## Goal

## Problem

## Scope

## Non Goals

# design.md

## Architecture

## Data Flow

## Module Changes

## API Design

# specs.md

Given:

When:

Then:

# tasks.md

Task:

Description:

Dependencies:

Acceptance Criteria:

# review.md

Architecture result:

Testing result:

Final status:

---

## 本仓库实例（中文导读）

- 已实例化为可直接复制使用的目录：`.ai/openspec/template/`（含 8 个带占位符的模板文件）。
- Android 项目的实际规格存放约定见 `android-requirements` 技能：`.ai/specs/<feature>/`（brief/requirements/design/tasks/traceability）。
- 通用流程：先跑 `requirement-analysis` 或 `openspec` 技能产出上述工件，再交给 `task-breakdown` / `implementation` 消费。
