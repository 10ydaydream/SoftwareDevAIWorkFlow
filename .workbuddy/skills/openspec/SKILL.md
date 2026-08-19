---
name: openspec
description: 通用 OpenSpec 规格生成技能（跨项目）。把已澄清需求展开为 proposal/design/specs/tasks。完整流程以 .agent/skills-generic/openspec/SKILL.md 为真源。
agent_created: true
---

# OpenSpec（WorkBuddy 薄壳）

本技能是 WorkBuddy 的薄壳入口。完整流程、约束与检查项以 `.agent/skills-generic/openspec/SKILL.md` 为**唯一真源**。

执行步骤：

1. 先阅读并遵循本项目根的 `AGENTS.md`（或 `AGENTS.generic-template.md`）、`.ai/rules/`、`.ai/references/`。
2. 完整阅读 `.agent/skills-generic/openspec/SKILL.md`，严格按其工作流执行（按 `openspec/template/` 产出工件）。
3. 回复语言：默认且强制使用中文，仅专业术语保留英文。

注意：不要在本文件内维护流程细节。任何流程改动请直接修改 `.agent/skills-generic/openspec/SKILL.md`，避免双份内容漂移。
