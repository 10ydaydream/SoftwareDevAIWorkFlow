# GitHub Copilot Instructions / GitHub Copilot 指令

Follow `AGENTS.md` as the single source of truth for this repository.
请遵循 `AGENTS.md`，它是本仓库 AI 协作规则的唯一事实来源。

## 角色技能 / Role Skills

本仓库的 7 类角色各有对应技能，真源在 `.agent/skills/<name>/SKILL.md`。按角色触发时，agent 会读取对应 SKILL.md 并按 `.ai/references/orchestration-contract.md` 的 deliverable 结构返回（Test/Security/Performance 角色须含 `role_signoff` 门禁结论）。可在对话中用 `@.agent/skills/<name>/SKILL.md` 拉取对应技能：

- 产品/需求：`android-requirements`；架构：`android-architecture`
- 开发：`android-feature-dev` / `android-ui-platform` / `android-data-network` / `android-refactor` / `android-bugfix`
- 测试：`android-test-gen` / `android-e2e-acceptance`；发布：`android-quality-release`
- 安全：`android-security`；性能：`android-performance`；编排：`android-orchestrator`

桥接文件（已生成）：Claude Code `.claude/commands/*.md`、Cursor `.cursor/rules/*.mdc`、Codex `agents.toml`、Windsurf `.windsurfrules`、Aider `.aider.conf.yml`。详见 `.ai/references/tool-compatibility.md`。

