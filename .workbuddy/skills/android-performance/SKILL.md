---
name: android-performance
description: Use to measure, budget, and gate Android performance and stability using 2026 mainstream tooling (Android Profiler, Perfetto, Jetpack Benchmark/Macrobenchmark, Baseline Profile, LeakCanary, Firebase Performance Monitoring / Android Vitals), and to enforce a Performance gate.
agent_created: true
---

# Android Performance (WorkBuddy 薄壳)

本技能是 WorkBuddy 的薄壳入口。完整流程、约束与检查项以 `.ai/skills/packs/android/android-performance/SKILL.md` 为**唯一真源**。

执行步骤：

1. 先阅读并遵循本项目根的 `AGENTS.md`、`.ai/rules/`、`.ai/references/`（架构、分包、模块地图、API 契约、反模式）。
2. 完整阅读 `.ai/skills/packs/android/android-performance/SKILL.md`，严格按其 Workflow / Output 执行。
3. 回复语言：默认且强制使用中文，仅专业术语保留英文（见 `AGENTS.md` Language 硬约束）。

注意：不要在本文件内维护流程细节。任何流程改动请直接修改 `.ai/skills/packs/android/android-performance/SKILL.md`，避免双份内容漂移。
