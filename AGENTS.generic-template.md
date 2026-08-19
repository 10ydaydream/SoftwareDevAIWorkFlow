<!--
本文件来源：AI_Native_Engineering_Workflow_Package.zip / AGENTS.md
定位：通用（非 Android）项目的 AGENTS.md 填空模板。
用法：复制到目标仓库根，改名为 AGENTS.md，把 [TBD] 替换为项目真实信息；
其余已写死的"AI 行为/校验"规则可直接沿用。Android 项目请用本仓库主 AGENTS.md。
-->

# AGENTS.md Enterprise Template

## Project Identity

Project: [TBD]
Description: [TBD]

## Technology Stack

Language: [TBD]

Framework: [TBD]

Build System: [TBD]

Testing: [TBD]

Deployment: [TBD]

## Architecture Rules

Example:

-   Follow Clean Architecture
-   Domain layer cannot depend on Android framework
-   Feature modules cannot depend on each other directly

## Development Workflow

Before coding:

1.  Analyze requirement
2.  Read project context
3.  Create OpenSpec
4.  Confirm design
5.  Implement
6.  Test
7.  Review

## AI Behavior Rules

AI must:

-   Explain impact before changing architecture
-   Prefer existing patterns
-   Add tests for new logic
-   Update documentation

AI must not:

-   Randomly refactor
-   Introduce dependencies without approval
-   Ignore existing conventions

## Validation Rules

Before completion:

-   Build passes
-   Tests pass
-   Review completed

---

## 与本仓库主 AGENTS.md 的关系（中文导读）

- 本文件是**通用填空版**：适用于后端 / 前端 / iOS / 数据 / 基础设施等非 Android 仓库。
- 本仓库主 `AGENTS.md` 是 **Android 专精版**：含七角色模型、PBF 分包、Kotlin/Compose 约束、stop condition 与门禁。
- 通用项目推荐技能链：`.agent/skills-generic/` 下的 requirement-analysis → openspec → task-breakdown → implementation → testing → review → release → learning。
- 复制时务必连同 `.ai/`（如存在）、`.agent/skills-generic/`、`.workbuddy/skills/` 一并带上（多为隐藏目录）。
