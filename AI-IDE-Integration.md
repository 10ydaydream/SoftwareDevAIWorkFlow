<!--
本文件来源：AI_Native_Engineering_Workflow_Package.zip / AI-IDE-Integration.md
定位：跨 AI 编码工具的接入方式 + 推荐仓库布局。
-->

# Codex Claude Code Continue Integration

## Common Structure

All AI coding tools should read:

-   AGENTS.md
-   Rules
-   Skills
-   OpenSpec

## Codex

Use:

-   AGENTS.md as entry point
-   Skills for repeatable workflows
-   Specs as implementation source

## Claude Code

Use:

-   Project instructions
-   Skill files
-   Context documents

## Continue

Recommended:

-   Workspace rules
-   Local documentation
-   Model specific prompts

## Unified Workflow

User Request

-> Task Router (Simple / Normal / Complex)

-> Requirement Skill

-> OpenSpec

-> Task Breakdown

-> Implementation

-> Review

-> Release

## Recommended Repository Layout

.ai/

agents/

skills/

openspec/

docs/

---

## 本仓库的布局对照（中文导读）

上面的"推荐布局"在本仓库中具体落点为：

| 推荐项 | 本仓库实际路径 | 说明 |
| --- | --- | --- |
| `AGENTS.md` | `AGENTS.md`（Android）/ `AGENTS.generic-template.md`（通用填空） | 规则总入口 |
| `Rules` | `.ai/rules/` + 各工具入口（`.cursor/`、`.github/`、`CLAUDE.md`、`GEMINI.md`、`.windsurfrules`、`.aider.conf.yml`） | 约束层 |
| `Skills` | `.agent/skills/`（Android 真源）+ `.agent/skills-generic/`（通用真源）+ `.workbuddy/skills/`（薄壳） | 可复用任务流程层 |
| `OpenSpec` | `openspec/template/`（模板）+ 项目内 `specs/<feature>/`（实例） | 规格驱动真相来源 |
| `docs/` | `README.md`、`使用教程.md`、本文件、方法论文档 | 说明文档 |

桥接文件（由 `.ai/scripts/gen_bridges.py` 生成，改技能后重跑刷新）：

- Cursor：`.cursor/rules/*.mdc` + `android-role-routing.mdc`
- Claude Code：`.claude/commands/*.md`
- Codex：根 `agents.toml`
- Windsurf：`.windsurfrules`
- Aider：`.aider.conf.yml`

> 原则不变：**同一份项目知识，多种 AI 工具读取**。新增的内核技能（`.agent/skills-generic/`）同样会被 `gen_bridges.py` 桥接到 Cursor / Claude Code / Windsurf / Aider，并经 `.workbuddy/skills/` 薄壳在 WorkBuddy 中触发。
