---
name: task-router
description: 通用任务分流技能（跨项目）。接到任务先判断 Simple / Normal / Complex，定角色与技能、定是否需要 OpenSpec、定验证级别，并结合模型能力档案定监督级别（OV0–OV3+），避免简单任务过度流程化、复杂任务漏验证、不可信执行者获得过高自主度。完整流程以 .ai/skills/kernel/task-router/SKILL.md 为真源。
agent_created: true
---

# Task Router（WorkBuddy 薄壳）

本技能是 WorkBuddy 的薄壳入口。完整流程、约束与检查项以 `.ai/skills/kernel/task-router/SKILL.md` 为**唯一真源**。

执行步骤：

1. 先阅读并遵循本项目根的 `AGENTS.md`（或 `.ai/AGENTS.generic-template.md`）、`.ai/rules/`、`.ai/references/`。
2. 读 `.ai/project/project-profile.yml` 的 `stacks`（能力包白名单）与 `tools`（工具白名单），确定本次可用的能力包与工具范围（内核技能始终可用；未启用的 pack 不加载；未启用的工具不要为其创建配置）。
3. 读 `.ai/project/model-profile.yml`（必要时 `.ai/model-catalog.yml` 的外部先验），按 `.ai/references/model-capability.md` 定 `stressed_axes` → `trust` → `oversight` → `human_gates`。**不得自评能力**。
4. 完整阅读 `.ai/skills/kernel/task-router/SKILL.md`，并按其引用的 `.ai/references/task-router.md` 评估维度后输出 `task_router` YAML 结论。
5. 回复语言：默认且强制使用中文，仅专业术语保留英文。

注意：不要在本文件内维护流程细节。任何流程改动请直接修改 `.ai/skills/kernel/task-router/SKILL.md`，避免双份内容漂移。
