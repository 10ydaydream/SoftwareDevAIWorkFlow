# Claude Code 指令

规则总入口是 `AGENTS.md`（本文件只做索引，不重复规则）。斜杠命令由
`.ai/scripts/gen_bridges.py` 依据 `.ai/project/project-profile.yml` 生成于 `.claude/commands/`。

## 能力包 android 的角色命令

| 角色 | 命令 |
|---|---|
| 产品 Product | `/android-requirements` |
| 架构 Tech Lead | `/android-architecture` |
| 开发 Dev | `/android-feature-dev` |
| 测试 Test | `/android-test-gen` |
| 发布 DevOps | `/android-quality-release` |
| 安全与隐私 Security | `/android-security` |
| 性能 / SRE | `/android-performance` |
| 编排 Orchestrator | `/android-orchestrator` |

## 内核技能命令（跨项目）

| 角色 | 命令 |
|---|---|
| 架构 Tech Lead | `/api-contract-first` |
| 编排 Task Router | `/task-router` |
| 产品 Product | `/requirement-analysis` |
| 产品 Product | `/openspec` |
| 架构 Tech Lead | `/task-breakdown` |
| 开发 Dev | `/implementation` |
| 测试 Test | `/testing` |
| 测试 Test | `/review` |
| 开发 Dev | `/debug` |
| 发布 DevOps | `/release` |
| 知识 Knowledge | `/learning` |

## 纪律

- 动手前先按 `/task-router` 判车道与验证级别；监督级别（OV）见 `.ai/references/model-capability.md`。
- 命中 `AGENTS.md` stop condition 时停下并询问人类，不自行决定。
- 回复默认且强制使用中文，仅专业术语保留英文。
