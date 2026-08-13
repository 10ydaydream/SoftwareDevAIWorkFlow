# Claude Code Instructions / Claude Code 指令

Follow `AGENTS.md` as the single source of truth for this repository.
请遵循 `AGENTS.md`，它是本仓库 AI 协作规则的唯一事实来源。

## 角色技能 / Role Skills

本仓库的 7 类角色各有对应技能，真源在 `.agent/skills/<name>/SKILL.md`。已生成 Claude Code 斜杠命令，按角色直接触发：

- `/android-requirements`（产品）、`/android-architecture`（架构）
- `/android-feature-dev`、`/android-ui-platform`、`/android-data-network`、`/android-refactor`、`/android-bugfix`（开发）
- `/android-test-gen`、`/android-e2e-acceptance`（测试）
- `/android-quality-release`（发布）、`/android-security`（安全）、`/android-performance`（性能）
- `/android-orchestrator`（主 agent 编排层，role-first 拆分+派发+汇总+门禁）

触发时角色 agent 会读取对应 SKILL.md，并按 `.ai/references/orchestration-contract.md` 的 deliverable 结构返回（Test/Security/Performance 角色须含 `role_signoff` 门禁结论）。命中 AGENTS.md stop condition 一律上报人类。

