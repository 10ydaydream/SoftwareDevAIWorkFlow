---
name: android-security
description: Use to review Android code, configuration, and dependencies for security and privacy risks using 2026 mainstream practices (OWASP MASVS/MASTG, secret scanning, dependency CVE scanning, network/permission/privacy review), and to gate releases on a Security gate.
agent_created: true
---

# Android Security (WorkBuddy 薄壳)

本技能是 WorkBuddy 的薄壳入口。完整流程、约束与检查项以 `.ai/skills/packs/android/android-security/SKILL.md` 为**唯一真源**。

执行步骤：

1. 先阅读并遵循本项目根的 `AGENTS.md`、`.ai/rules/`、`.ai/references/`（架构、分包、模块地图、API 契约、反模式、混淆规范）。
2. 完整阅读 `.ai/skills/packs/android/android-security/SKILL.md`，严格按其 Workflow / Output 执行。
3. 回复语言：默认且强制使用中文，仅专业术语保留英文（见 `AGENTS.md` Language 硬约束）。

注意：不要在本文件内维护流程细节。任何流程改动请直接修改 `.ai/skills/packs/android/android-security/SKILL.md`，避免双份内容漂移。
