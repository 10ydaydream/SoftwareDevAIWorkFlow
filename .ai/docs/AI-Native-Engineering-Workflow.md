<!--
本文件来源：AI_Native_Engineering_Workflow_Package.zip / .ai/docs/AI-Native-Engineering-Workflow.md
定位：整套 AIWorkflow 的「方法论总纲」，描述 AI 原生工程工作流的完整生命周期与核心原则。
与本仓库的关系：本仓库的 Android 专属实现（README.md + .ai/skills/packs/android/ + .ai/）是对本总纲的具体落地；
非 Android 项目可直接复用本总纲 + .ai/skills/kernel/ 内核技能层（并按画像启用/新建能力包）。
-->

# AI Native Engineering Workflow

## Overview

This document defines an AI Native software development workflow based on:

-   SuperPower engineering workflow
-   OpenSpec specification driven development
-   mattpocock/skills style reusable skills
-   AGENTS.md project context
-   AI assisted engineering automation

The goal is to let AI participate in the complete software lifecycle:

Requirement -> Specification -> Design -> Implementation -> Review
-> Release -> Knowledge

## Core Principles

1.  AI does not directly jump from requirement to code.
2.  Every task is first routed (Simple / Normal / Complex) to the right process strength.
3.  Every feature starts with context analysis.
4.  Every implementation has a specification.
5.  Every change has validation criteria.
6.  Every decision is recorded.
7.  No completion claim without execution evidence (`Reasoning != Evidence`).

## Lifecycle

### Phase 1 Requirement Analysis

Input: - PRD - Issue - User feedback

AI tasks: - Understand business goal - Analyze existing architecture -
Identify affected modules - Ask missing questions

Output: - Requirement document - Scope - Non-goals - Acceptance
criteria - Risks

### Phase 2 OpenSpec Design

Create:

-   proposal.md
-   design.md
-   specs.md
-   tasks.md

The specification becomes the source of truth.

### Phase 3 Task Planning

Break features into:

-   Small tasks
-   Clear dependencies
-   Acceptance criteria
-   Test requirements

### Phase 4 Implementation

Recommended order:

Domain model -> Interface -> Test -> Implementation -> UI

### Phase 5 Verification

Run:

-   Unit tests
-   Integration tests
-   Static analysis
-   Manual validation

### Phase 6 Review

AI reviews:

-   Architecture
-   Security
-   Performance
-   Maintainability
-   Coding standards

### Phase 7 Release

Generate:

-   Changelog
-   Release notes
-   Migration notes

### Phase 8 Knowledge Management

Store:

-   Decisions
-   Solutions
-   Lessons learned

## Long Term Goal

Build an AI engineering system where AI acts as:

-   Product analyst
-   Architect assistant
-   Developer assistant
-   Reviewer
-   Documentation maintainer

---

## 本仓库的落地映射（中文导读）

上面 8 个阶段在本仓库中由两层共同实现：

| 阶段 | Android 项目（android 能力包） | 任意项目（内核） |
| --- | --- | --- |
| 0 任务分流 | `task-router`（Simple / Normal / Complex + 验证级别） | `task-router` (.ai/skills/kernel) |
| 1 需求分析 | `android-requirements` (.ai/skills/packs/android) | `requirement-analysis` (.ai/skills/kernel) |
| 2 规格设计 | `.ai/specs/<feature>/` (brief/requirements/design/tasks/traceability) | `.ai/openspec/<feature>/` + `.ai/openspec/template/` |
| 3 任务拆分 | `android-orchestrator` (role-first) | `task-breakdown` (.ai/skills/kernel) |
| 4 实现 | `android-feature-dev` / `ui-platform` / `data-network` / `refactor` / `bugfix` | `implementation` |
| 5 验证 | `android-test-gen` / `android-e2e-acceptance` | `testing` |
| 6 评审 | `android-architecture` / `android-security` / `android-performance` | `review` |
| 7 交付 | `android-quality-release` | `release` |
| 8 知识沉淀 | `.ai/references/` 更新 + `.ai/specs/<feature>/` 存档 | `learning` |

- 内核技能真源：`.ai/skills/kernel/`（跨项目、与语言/框架无关，始终加载）。
- OpenSpec 标准模板：`.ai/openspec/template/`（`.ai/docs/OpenSpec-Feature-Template.md` 的实例化）。
- 跨工具接入与推荐仓库布局：`.ai/docs/AI-IDE-Integration.md`。
- 通用 `AGENTS.md` 填空模板：`.ai/AGENTS.generic-template.md`。
