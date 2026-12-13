# GitHub Copilot 指令

规则总入口是 `AGENTS.md`；本文件只做技能索引。Copilot 编排能力较弱，请按角色顺序
单 agent 扮演，且**不得省略** Test sign-off / Security / Performance 门禁自检。

## 能力包（按 `.ai/project/project-profile.yml` 的 `stacks` 加载）

- android 能力包（`.ai/skills/packs/android/`）：product android-requirements；architecture android-architecture；dev android-feature-dev / android-ui-platform / android-data-network / android-refactor / android-bugfix；test android-test-gen / android-e2e-acceptance；release android-quality-release；security android-security；performance android-performance；编排 android-orchestrator

## 内核技能（跨项目）

- 架构 Tech Lead：`.ai/skills/kernel/api-contract-first/SKILL.md`
- 编排 Task Router：`.ai/skills/kernel/task-router/SKILL.md`
- 产品 Product：`.ai/skills/kernel/requirement-analysis/SKILL.md`
- 产品 Product：`.ai/skills/kernel/openspec/SKILL.md`
- 架构 Tech Lead：`.ai/skills/kernel/task-breakdown/SKILL.md`
- 开发 Dev：`.ai/skills/kernel/implementation/SKILL.md`
- 测试 Test：`.ai/skills/kernel/testing/SKILL.md`
- 测试 Test：`.ai/skills/kernel/review/SKILL.md`
- 开发 Dev：`.ai/skills/kernel/debug/SKILL.md`
- 发布 DevOps：`.ai/skills/kernel/release/SKILL.md`
- 知识 Knowledge：`.ai/skills/kernel/learning/SKILL.md`

## 纪律

- 动手前先按 `.ai/references/task-router.md` 判车道与验证级别（Simple / Normal / Complex）。
- 命中 `AGENTS.md` stop condition 时上报人类，不自行决定。
- 回复默认且强制使用中文，仅专业术语保留英文。
