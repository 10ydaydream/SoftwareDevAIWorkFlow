---
name: android-ui-platform
description: Use when changing Android UI, Jetpack Compose, traditional View system, lifecycle behavior, navigation, permissions, accessibility, or resources.
agent_created: true
---

# Android UI & Platform (WorkBuddy 薄壳)

本技能是 WorkBuddy 的薄壳入口。完整流程、约束与检查项以 `.ai/skills/packs/android/android-ui-platform/SKILL.md` 为**唯一真源**。

执行步骤：

1. 先阅读并遵循本项目根的 `AGENTS.md`、`.ai/rules/`、`.ai/references/`（架构、分包、模块地图、API 契约、反模式）。
2. 完整阅读 `.ai/skills/packs/android/android-ui-platform/SKILL.md`，严格按其 Workflow / Checks / Output 执行。
3. 回复语言：默认且强制使用中文，仅专业术语保留英文（见 `AGENTS.md` Language 硬约束）。
4. 进入具体实现前，先确认 `.ai/project/rules/project-rules.md` 的 `Architecture style`（auto-detected MVVM|MVI）；若未落档，运行 `.ai/scripts/detect_arch.py` 并落档后再按 `.ai/skills/packs/android` 源 skill 的 MVI/MVVM 双模契约执行。

注意：不要在本文件内维护流程细节。任何流程改动请直接修改 `.ai/skills/packs/android/android-ui-platform/SKILL.md`，避免双份内容漂移。
