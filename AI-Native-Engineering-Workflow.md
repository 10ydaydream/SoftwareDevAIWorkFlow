<!--
本文件来源：AI_Native_Engineering_Workflow_Package.zip / AI-Native-Engineering-Workflow.md
定位：整套 AIWorkflow 的「方法论总纲」，描述 AI 原生工程工作流的完整生命周期与核心原则。
与本仓库的关系：本仓库的 Android 专属实现（README.md + .agent/skills/ + .ai/）是对本总纲的具体落地；
非 Android 项目可直接复用本总纲 + .agent/skills-generic/ 通用技能层。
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
2.  Every feature starts with context analysis.
3.  Every implementation has a specification.
4.  Every change has validation criteria.
5.  Every decision is recorded.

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

| 阶段 | Android 项目（本仓库主实现） | 任意项目（通用层） |
| --- | --- | --- |
| 1 需求分析 | `android-requirements` (.agent/skills) | `requirement-analysis` (.agent/skills-generic) |
| 2 规格设计 | `specs/<feature>/` (brief/requirements/design/tasks/traceability) | `openspec/` + `openspec/template/` |
| 3 任务拆分 | `android-orchestrator` (role-first) | `task-breakdown` (.agent/skills-generic) |
| 4 实现 | `android-feature-dev` / `ui-platform` / `data-network` / `refactor` / `bugfix` | `implementation` |
| 5 验证 | `android-test-gen` / `android-e2e-acceptance` | `testing` |
| 6 评审 | `android-architecture` / `android-security` / `android-performance` | `review` |
| 7 交付 | `android-quality-release` | `release` |
| 8 知识沉淀 | `.ai/references/` 更新 + `specs/<feature>/` 存档 | `learning` |

- 通用层技能真源：`.agent/skills-generic/`（跨项目、与语言/框架无关）。
- OpenSpec 标准模板：`openspec/template/`（`OpenSpec-Feature-Template.md` 的实例化）。
- 跨工具接入与推荐仓库布局：`AI-IDE-Integration.md`。
- 通用 `AGENTS.md` 填空模板：`AGENTS.generic-template.md`。
