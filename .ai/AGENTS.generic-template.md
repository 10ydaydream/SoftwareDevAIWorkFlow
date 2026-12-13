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

0.  Classify the task (task-router): Simple / Normal / Complex, set verification level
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
-   Load only the capability packs declared in `.ai/project/project-profile.yml` (`stacks`); the kernel is always on

AI must not:

-   Randomly refactor
-   Introduce dependencies without approval
-   Ignore existing conventions
-   Copy this workflow template to support a new stack (add a capability pack instead)

## Validation Rules

Before completion:

-   Build passes
-   Tests pass (at the level set by task-router: Basic / Standard / Strict)
-   Review completed
-   No completion claim without execution evidence (`Reasoning != Evidence`)

## 参考（AIWorkflow 内核层）

-   任务分流：`.ai/references/task-router.md`（Simple / Normal / Complex + 验证级别）
-   内核与能力包边界：`.ai/references/packs.md`（全栈扩展方式）
-   项目画像：`.ai/project/project-profile.yml`（声明启用哪些技术栈）；探测脚本 `.ai/scripts/detect_stack.py`
-   验证与 DoD：`.ai/references/verification-standard.md`
-   反模式与人工审批：`.ai/references/anti-patterns.md`
-   交接模板：`.ai/references/handoff-template.md`

---

## 与本仓库主 AGENTS.md 的关系（中文导读）

- 本文件是**通用填空版**：适用于后端 / 前端 / iOS / 数据 / 基础设施等非 Android 仓库。
- 本仓库主 `AGENTS.md` 是 **Android 专精版**：含七角色模型、PBF 分包、Kotlin/Compose 约束、stop condition 与门禁。
- 通用项目推荐技能链：`.ai/skills/kernel/` 下的 task-router → requirement-analysis → openspec → task-breakdown → implementation → testing → review → release → learning。
- 复制时只需要带两样：整个 `.ai/`（隐藏目录，用 `cp -a`）与本文件改名后的 `AGENTS.md`。工具桥接（`.workbuddy/`、`.cursor/` 等）在目标项目跑一次 `.ai/scripts/gen_bridges.py` 即可按画像生成，无需搬运。
