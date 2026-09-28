# AIWorkflow

AIWorkflow 是一套面向 Android 项目的 AI 辅助开发工作流模板。它不是某一个 AI 工具的专属配置，而是一套可以被 Gemini in Android Studio、Codex、Claude、Cursor、Qoder、Copilot Agent 或企业内部模型网关共同引用的工程资产。

核心目标：把项目知识沉淀到版本化文件里，而不是散落在一次性聊天记录里。`AGENTS.md` 作为调度入口，`.ai/rules/` 作为约束层，`.ai/references/` 作为事实参考层，`.agent/skills/` 作为可复用任务流程层。

流程上以 **Task Router 分流为先**：动手前先判 Simple / Normal / Complex，再决定是否需要规格与用多强的验证；只有 Complex 车道才进入七角色编排。见[任务分流](#任务分流先定流程强度再动手--task-router)。

代码组织层面统一采用 **Package By Feature (PBF)**：顶层按业务功能切分，层次结构存在于 feature 内部，配合 `internal` 可见性与 api/impl 模块拆分，让功能模块在编译期就相互隔离。规则见 [`.ai/references/package-structure.md`](.ai/references/package-structure.md)。

实操步骤（复制模板 → 用 AI 补 TBD → 跑需求 → 进入编排）见 [使用教程.md](使用教程.md)。

## 目录结构

```text
AIWorkflow/
├── README.md
├── AGENTS.md                      # 规则总入口（所有 AI 工具共读）
├── CLAUDE.md                      # Claude Code 入口（指向 AGENTS.md）
├── GEMINI.md                      # Gemini 入口（指向 AGENTS.md）
├── AI-Native-Engineering-Workflow.md  # 方法论文档（总纲，来自压缩包）
├── AI-IDE-Integration.md             # 跨工具接入与推荐仓库布局（来自压缩包）
├── OpenSpec-Feature-Template.md      # OpenSpec 单 feature 模板（来自压缩包）
├── AGENTS.generic-template.md        # 通用 AGENTS.md 填空模板（非 Android 项目用，来自压缩包）
├── project-profile.yml               # ★ 项目画像：声明启用哪些技术栈（决定加载哪些能力包）
├── model-profile.yml                 # ★ 执行者能力档案：六轴评级 / 探测证据 / incidents（决定监督级别 OV）
├── openspec/                       # OpenSpec 标准模板目录
│   └── template/                   # context/proposal/design/api/data-model/test-plan/tasks/review
├── .ai/                          # 规则层 + 事实参考层
│   ├── prompts/
│   │   ├── common.prompt.md
│   │   └── project.prompt.md
│   ├── rules/
│   │   ├── common-rules.md
│   │   └── project-rules.md
│   ├── references/
│   │   ├── architecture.md
│   │   ├── package-structure.md
│   │   ├── module-map.md
   │   ├── key-classes.md
│   │   ├── api-contracts.md
│   │   ├── conventions.md
│   │   ├── obfuscation.md
│   │   ├── orchestration-contract.md   # 子 agent 任务契约（brief/deliverable/report）
│   │   ├── task-router.md              # 任务分流（Simple/Normal/Complex + 验证级别 + OpenSpec 判据）
│   │   ├── verification-standard.md    # 三级验证 + 证据层级 + Definition of Done + 汇报模板
│   │   ├── anti-patterns.md            # 反模式 + 人工审批清单 + Git 安全
│   │   ├── handoff-template.md         # 未完成任务时的交接工件
│   │   ├── prompt-templates.md         # Router / 标准 / 复杂任务 / Bugfix / Review prompt
│   │   ├── packs.md                    # ★ 内核与能力包边界（全栈扩展方式 + 新增 pack 步骤）
│   │   ├── model-capability.md         # ★ 模型能力六轴 + 监督级别 OV0–OV3+ + 棘轮规则
│   │   ├── tool-compatibility.md       # 跨工具兼容性矩阵（角色模型生效范围与接入）
│   │   ├── android-kotlin-defaults.md  # Android/Kotlin 详细默认规范（按需加载，AGENTS.md 仅留要点）
│   │   └── role-first-example.md       # role-first 实例（登录流程 epic 拆分样例）
│   └── checklists/
│       ├── self-review.md
│       └── pr-review.md
├── .agent/                       # 多工具技能真源（内核 + 能力包）
│   ├── skills/                   # 能力包 android（历史目录名，画像 pack_dirs 映射）
│       ├── android-architecture/
│       ├── android-bugfix/
│       ├── android-data-network/
│       ├── android-feature-dev/
│       ├── android-quality-release/
│       ├── android-refactor/
│       ├── android-test-gen/
│       ├── android-ui-platform/
│       ├── android-orchestrator/        # 主 agent 编排层（拆分+派发+汇总）
│       ├── android-requirements/        # 需求分析（规格驱动，2026 主流）
│       ├── android-security/            # 安全与隐私门禁（2026 主流）
│       ├── android-performance/         # 性能 / SRE 门禁（2026 主流）
│       ├── android-e2e-acceptance/      # 端到端/验收测试（2026 主流）
│   ├── skills-generic/           # 内核技能（与语言/框架无关，始终加载）
│       ├── task-router/          # ★ 任务分流：读画像 → Simple/Normal/Complex + 验证级别
│       ├── requirement-analysis/  # 模糊需求 → 可测工程需求
│       ├── openspec/             # 生成 proposal/design/specs/tasks
│       ├── task-breakdown/       # feature 拆为小任务+依赖+验收+测试
│       ├── implementation/       # 按规格实现（TDD 优先、最小改动）
│       ├── testing/              # 单元/集成/回归验证
│       ├── review/               # 架构/质量/安全/性能工程评审
│       ├── debug/                # 复现→分析→修复→回归
│       ├── release/              # changelog/release notes/迁移说明
│       └── learning/             # 决策/方案/经验沉淀
│   └── skills-<stack>/           # 新增能力包按此约定放置（自动发现，无需登记）
├── .ai/scripts/
│   ├── detect_arch.py            # 探测 MVI / MVVM（Android）
│   ├── detect_stack.py           # ★ 探测技术栈，产出 project-profile.yml 的 stacks 建议
│   ├── gen_bridges.py            # 按画像生成桥接 + 剪除已停用 pack 的残留桥接
│   └── model_sync.py             # ★ 同步公开榜单，产出 model-catalog.yml（先验）
├── .ai/model-sources.yml         # 榜单源登记 + 榜单指标 → 能力轴折算表
├── .ai/model-benchmarks.local.yml  # 离线 / 手工基准覆盖（内网可用）
├── .ai/model-catalog.yml         # ★ 自动生成：外部榜单先验目录（7 天周期刷新，勿手工编辑）
├── .cursor/                      # Cursor 项目规则入口
│   └── rules/
│       └── android-ai-agent.mdc
├── .github/                      # GitHub Copilot 入口
│   └── copilot-instructions.md
└── .workbuddy/                   # WorkBuddy 技能（薄壳，指向 .agent/skills*）
    └── skills/
        ├── android-architecture/     # 薄壳：跳转 .agent/skills/android-architecture
        ├── android-bugfix/           # 薄壳
        ├── android-data-network/     # 薄壳
        ├── android-feature-dev/      # 薄壳
        ├── android-quality-release/  # 薄壳
        ├── android-refactor/         # 薄壳
        ├── android-test-gen/         # 薄壳
        ├── android-orchestrator/     # 薄壳：主 agent 编排层
        ├── android-requirements/     # 薄壳：需求分析（规格驱动）
        ├── android-security/          # 薄壳：安全与隐私门禁
        ├── android-performance/       # 薄壳：性能 / SRE 门禁
        ├── android-e2e-acceptance/   # 薄壳：端到端/验收测试
        ├── android-ui-platform/      # 薄壳
        ├── task-router/              # 薄壳：任务分流（内核技能）
        └── <kernel|pack 技能>        # 其余内核技能薄壳
└── docs/                        # 架构决策记录（ADR）与提案留档
    └── proposals/               # 已落地的架构 / 流程决策，如 mvi-auto-adapter.md、task-router-and-risk-driven-workflow.md、full-stack-composable-workflow.md
```

## 内核层 / Kernel Layer（来自压缩包，补全与提效）

本仓库原本是一套 **Android 专属** 的 AI 工作流（13 个 Android 技能 + `.ai/` 事实参考层）。压缩包 `AI_Native_Engineering_Workflow_Package.zip` 提供的是同一套理念的**通用方法论与跨项目技能骨架**，现已构成**内核层**：与语言 / 框架无关、始终加载。技术栈专属的部分则是**能力包**，按项目画像条件加载（见下节「全栈扩展」）。

> 术语说明：本文件早期把这一层称作"通用层 / Generic Layer"。引入「内核 + 能力包」模型后统一改称**内核（kernel）**；"通用"一词只在与"栈专属"对照时作为形容词使用。

### 新增的内核层文件

| 文件 / 目录 | 来源 | 作用 |
| --- | --- | --- |
| `AI-Native-Engineering-Workflow.md` | 压缩包 | 方法论文档（总纲）：8 阶段生命周期与核心原则 |
| `AI-IDE-Integration.md` | 压缩包 | 跨工具接入方式 + 推荐仓库布局（Codex / Claude Code / Continue） |
| `OpenSpec-Feature-Template.md` | 压缩包 | OpenSpec 单 feature 工件模板说明 |
| `AGENTS.generic-template.md` | 压缩包 | 内核版 `AGENTS.md` 填空模板（非 Android 项目复制改名即用） |
| `openspec/template/` | 由模板实例化 | 8 个可直接复制的规格模板（context/proposal/design/api/data-model/test-plan/tasks/review） |
| `.agent/skills-generic/` | 压缩包 `.agents-skills-template.md` + 本次整合 | **10 个内核技能真源**（与语言/框架无关，始终加载） |
| `.workbuddy/skills/<kernel>/` | 本次新增 | 10 个 WorkBuddy 薄壳，指向 `.agent/skills-generic/` |

### 内核技能链（任意项目可直接用）

```
task-router → requirement-analysis → openspec → task-breakdown → implementation
            → testing → review → release → learning
```

每个技能都是完整的 `SKILL.md`（含触发时机 / 工作流 / 输入 / 输出 / 硬约束 / 相关技能），并被 `gen_bridges.py` 自动桥接到 Cursor / Claude Code / Codex / Windsurf / Aider，与 Android 技能走同一套"改技能 → 重跑脚本刷新桥接"的机制。

### 与 Android 层的关系

- **Android 项目**：沿用原有 13 个 Android 技能 + 七角色编排（`android-orchestrator`）+ `.ai/` 事实层。
- **非 Android 项目**：复制 `AGENTS.generic-template.md`（改名 `AGENTS.md`）+ `openspec/template/` + `.agent/skills-generic/` + `.workbuddy/skills/`，即获得一套跨项目 AI 工作流。
- **同一份理念，两种专精**：规格驱动、角色门禁、知识沉淀的原则不变；只是 Android 层把"角色"进一步细化为产品/架构/开发/测试/发布/安全/性能七类并加了 stop condition 门禁。

### 提效要点

1. **复用而非重写**：通用技能与 Android 技能共享同一调度入口与桥接机制，新增一种项目类型只需补"专属层"，不必重建整套流程。
2. **规格即真相**：所有实现先有 `openspec/` 或 `specs/<feature>/`，避免 AI 直接由需求跳到代码（对应方法论文档核心原则 1-3）。
3. **一处维护**：技能真源放在 `.agent/skills*/`，薄壳与各工具桥接由脚本生成，避免多份内容漂移。

## 任务分流：先定流程强度，再动手 / Task Router

在既有的七角色编排**之前**，增加一道**分流决策**：动手前先判断"本任务该用多强的工程流程"，避免两种典型失败——简单任务被过度流程化（Too much ceremony），复杂任务被轻率跳过（漏需求、无验证）。

| 车道 | 判据 | 走法 |
| --- | --- | --- |
| **Simple** | 单/少量文件、需求明确、不改架构、低风险 | 直接执行：Inspect → Implement → Test → Verify（**Basic** 验证） |
| **Normal** | 多文件、需 exploration、需测试、可能有 design decision | 按需选 1-3 个专家技能；歧义先澄清；必要时 OpenSpec（**Standard** 验证） |
| **Complex** | 跨模块、architecture change、migration、高风险、多阶段 | 交给 `android-orchestrator` 走完整七角色流水线（**Strict** 验证） |

- 判据与 `task_router` YAML 输出 schema：`.ai/references/task-router.md`；可触发技能：`.agent/skills-generic/task-router/`（WorkBuddy 等工具可用 `/task-router`）。
- 验证强度分级（Basic / Standard / Strict）、证据层级（`Reasoning ≠ Evidence`）、Definition of Done、统一汇报模板：`.ai/references/verification-standard.md`。
- 不做什么（反模式）、运行环境层的人工审批清单、Git 危险操作：`.ai/references/anti-patterns.md`。
- 未完成任务时的交接工件：`.ai/references/handoff-template.md`；可复制的 Router / 标准 / 复杂任务 prompt：`.ai/references/prompt-templates.md`。
- **完整实操教程**：[`使用教程.md` 第 15 节](使用教程.md)（三条车道怎么走、怎么跑 Router、分流示例、验证分级、DoD 与汇报、反模式与审批、Handoff、自检清单）＋ [附录 A 速查卡](使用教程.md)。

> 三条最重要的纪律：**1) 不要过度流程化；2) 不要无证据宣称完成；3) 风险越高，工程纪律越强。**

## 全栈扩展：内核 + 能力包 / Kernel + Packs

要把这套流程用到 Android 之外（后端 / Web / Native / CI-CD / 数据…），**不要按项目类型复制出 N 份模板**——那会导致"改一次内核要同步 N 份"的规则漂移。正确做法是**一份内核 + 若干能力包 + 每个项目一份薄画像**，按项目声明的技术栈**条件加载**。

| 层 | 内容 | 加载策略 |
| --- | --- | --- |
| **内核** | `.ai/rules/`、`.ai/references/`、`.agent/skills-generic/`、`AGENTS.md` | 始终加载 |
| **能力包** | `.agent/skills/`（android）、`.agent/skills-<stack>/`（新） | 仅加载 `project-profile.yml` 的 `stacks` 中声明的 |
| **项目画像** | `project-profile.yml` + `AGENTS.md` 的 Project Overlay + `.ai/references/` 事实 | 每个项目一份，薄 |

**唯一判据**：能被 ≥2 个技术栈用到、且与框架/语言无关 → 进内核；只服务一个栈 → 做能力包。

已规划/已有的能力包：`android`（现有 13 技能）、`web`、`backend`、`native`、`cicd`。pack 应随真实项目增量补齐，**不要提前建空 pack**。

工作方式：

```bash
# 1) 目标项目（或模板仓库）先探测技术栈
python .ai/scripts/detect_stack.py .        # 输出 detected:android,native + 证据
# 2) 人工确认后写入 project-profile.yml 的 stacks，并更新 last_verified
# 3) 按画像生成桥接（内核 + 已启用 pack；自动剪除已停用 pack 的残留桥接）
python .ai/scripts/gen_bridges.py
```

- 边界判据、目录约定、新增 pack 步骤、四个坑：`.ai/references/packs.md`
- 画像字段与最小 YAML 子集：`project-profile.yml` 注释 + `packs.md` 第 6 节
- Task Router 第 0 步即"读画像 → 定 pack"：`.ai/references/task-router.md`
- 完整教程：`使用教程.md` 第 17 节

> 何时才该真的分叉成独立仓库（某栈规则淹没内核 / 团队与许可证边界不同 / 发布节奏差异极大）见 `packs.md` 第 10 节。

## 整体流程（编排模式）

推荐以编排模式跑完整开发流程（需求 → 设计 → 实现 → 验证 → 交付），大任务由 `android-orchestrator` 主 agent 统一编排。**进入编排前先跑 `task-router` 分流**（见上节）：Simple / Normal 走轻量车道，不进入以下编排；只有 Complex 才继续。

0. **需求与规格（android-requirements）**：把 PRD/截图/Figma/用户故事等多模态输入，整理为 `specs/<feature>/` 下的 brief → requirements（EARS 验收标准）→ design → tasks，并生成 需求→模块→测试 追溯矩阵。这是所有后续子任务的真相来源。
1. **编排与拆分（android-orchestrator）**：大任务按「先定角色、再定技能」（role-first）拆为原子子任务，每个子任务带 `role` 字段，派发给对应资深角色的最合适 specialist skill / 子 agent，携带 scope + 验收标准 + 约束 + 上下文引用（契约见 `.ai/references/orchestration-contract.md`）。
2. **上下文加载**：子 agent 必须先阅读 `AGENTS.md`、相关 `rules`、`references` 和目标模块代码，再开始设计。
3. **技术设计**：子 agent 输出简短实现计划，列出预计修改文件，并说明模块边界、依赖或业务风险。
4. **开发实现**：按小步垂直切片推进，优先完成 `UI State`、`ViewModel`、`Domain/UseCase`、`Data/Repository`、测试。
5. **自查闭环**：子 agent 按 `.ai/checklists/self-review.md` 检查生成代码，并返回契约规定的 deliverable（非自由文本）。
6. **验证执行（android-e2e-acceptance）**：分层验证——单元/Robolectric、集成、功能/E2E（Espresso/Maestro）、真机/设备云（Firebase Test Lab Robo、BrowserStack 等）、视觉回归、性能（Android Profiler）；涉及设备能力补充真机/模拟器验证；每条验收标准映射到测试。
7. **汇总与门禁（android-orchestrator）**：主 agent 聚合子 agent deliverable，中心化检查 PBF/module-map 违规、混淆 `@Keep`、重复实现，按门禁清单核对；任一未过则回到 spec/design。
8. **PR 交付**：AI 按 `.ai/checklists/pr-review.md` 生成变更摘要、测试证据、风险和回滚说明。
9. **知识沉淀**：当实现改变项目事实时，更新 `module-map.md`、`api-contracts.md`、`conventions.md`，以及新增的 `specs/<feature>/`。

## AI 提供商适配

这套目录的设计原则是“同一份项目知识，多种 AI 工具读取”。不同提供商只需要适配文件名、加载方式或工具入口。

| 提供商                      | 建议适配方式                                                                 |
| ------------------------ | ---------------------------------------------------------------------- |
| Gemini in Android Studio | 保留 `AGENTS.md`；Skills 放在 `.agent/skills/`；使用 Agent Mode 时要求先读取引用文件。    |
| Codex                    | 保留 `AGENTS.md`；Skills 可以复制到 Codex skills，也可以作为项目文件直接引用。                |
| Claude Code              | 如团队需要，可把 `AGENTS.md` 同步到 `CLAUDE.md`；`.ai/` 目录继续作为项目上下文。                |
| Cursor                   | 可将 `.ai/rules/*.md` 转换为 `.cursor/rules/*.mdc`，用于自动加载规则。                 |
| Qoder                    | 保留 `AGENTS.md`；按 Qoder 的命令或 Skill 机制映射 `.agent/skills/`。               |
| Copilot Agent            | 将 `AGENTS.md` 和关键 `.ai/` 文件固定到 Workspace Instructions 或 Prompt Context。 |
| WorkBuddy                | 直接读取仓库根 `AGENTS.md` 作为规则文件；技能以 `.workbuddy/skills/` 薄壳入口经 `.agent/skills/` 执行。复制时务必带上 `.workbuddy/`（隐藏目录，易漏）。 |
| 企业内部模型网关                 | 将 `AGENTS.md` 注入为系统/开发者上下文，并按任务检索 `.ai/references/`。                    |

> 七类资深角色模型写在 `AGENTS.md`，对各工具的"生效范围"与接桥方式见 [`.ai/references/tool-compatibility.md`](.ai/references/tool-compatibility.md)（含「技能层按角色自动触发（跨工具）」一节）：规则层全工具通用；**按角色触发技能**靠 `AGENTS.md` 路由表 + 各工具原生接桥实现，跨工具可行，仅"运行时自动 spawn 子 agent"因工具而异；门禁（`role_signoff`）为契约约束，任意加载 AGENTS.md 的工具都应遵循。role-first 落地样例见 [`.ai/references/role-first-example.md`](.ai/references/role-first-example.md)。

### 已生成的桥接文件 / Generated Bridge Files

为让"按角色自动触发技能"在各工具真正可用，仓库已附带以下桥接文件（由 `.ai/scripts/gen_bridges.py` 生成，技能更新后可重跑刷新）：

| 工具 | 桥接文件 | 触发方式 |
| --- | --- | --- |
| Claude Code | `.claude/commands/<skill>.md`（13 Android + 10 通用 = 23 个） | 斜杠命令 `/android-security`、`/requirement-analysis` 等 |
| Cursor | `.cursor/rules/<skill>.mdc`（13 Android + 10 内核）+ `android-role-routing.mdc` | 编辑 Android 文件时按角色自动加载；通用技能按需加载 |
| Codex CLI | `agents.toml` | Multi-Agent v2 角色 agent + 10 个通用技能 agent |
| Windsurf | `.windsurfrules` | 规则自动加载（含通用技能段） |
| Aider | `.aider.conf.yml` | 始终读 AGENTS.md + `@` 引用技能（含通用技能映射） |

通用技能（`.agent/skills-generic/`）同样经 `gen_bridges.py` 桥接：Cursor 生成 `requirement-analysis.mdc` 等 10 个、Claude 生成 10 个斜杠命令、Codex 追加 10 个 `[agents.<name>]`、Windsurf / Aider 追加通用技能段。改通用技能后重跑脚本即可刷新全部桥接。

这些文件同样要在复制时带上（多为隐藏项）。

模型选择建议：

- 需求拆解、架构审查、复杂 bug：使用推理能力最强的模型。
- 样板代码、测试补齐、文档整理、小型重构：使用更快或成本更低的模型。
- 隐私敏感代码：使用企业版端点、本地模型或已审批的内部模型网关。
- 长任务：要求 AI 先输出计划，再分阶段给出验证结果。

## 编排与多工具协同 / Orchestration & Multi-Tool Collaboration

本模板默认"同一份项目知识，多种 AI 工具读取"。在 2026 的主流用法里，这进一步升级为"可协同、可编排"：

- **编排层**：`android-orchestrator` 作为主 agent，把大型/跨模块/跨 feature 任务拆为原子子任务，按契约（`.ai/references/orchestration-contract.md`）派发给各 specialist skill，再汇总成统一报告与门禁结论。
- **需求先行**：先用 `android-requirements` 产出规格驱动的 `specs/<feature>/`（brief/requirements/design/tasks/traceability），作为所有子任务的真相来源与"完成"定义。
- **端到端验证**：`android-e2e-acceptance` 提供分层测试策略与 agentic QA 闭环（Maestro MCP / Appium MCP 在模拟器上自写自跑自纠，Firebase Test Lab Robo 做发布前广覆盖），把每条验收标准映射到测试。
- **多工具各司其职**：同一份 `AGENTS.md` + `.ai/` + `.agent/skills/` 被不同工具读取；编排时按子任务难度选模型（推理强的做需求/架构/复杂 bug，便宜的做样板/测试/文档），但产物（spec、deliverable、报告）格式统一，可跨工具汇总。
- **七类资深角色**：编排按「产品 → 架构 → 开发 → 测试 →（发布 / 安全 / 性能）」的协作链拆分与签收。测试独立签收质量（质量否决权），安全与性能设门禁（高危 / 超预算一票否决）；`role` 字段与角色映射见 `.ai/references/orchestration-contract.md` 与 `android-orchestrator`。
- **人在回路**：所有 `AGENTS.md` stop condition（新 public API、跨 feature 依赖、`:core:*` 下沉、schema/route/DI 变更等）一律上报人类决策，不交由子 agent 自行批准。

> 这把原"各自独立读、各自跑"的多工具模式，升级为"共享知识 + 统一契约 + 主 agent 编排 + 人在回路"的工程流水线。

## 接入步骤

推荐把本项目当成“可直接复制的基线模板 + 项目特化叠加层”使用。

1. 复制基线：将以下文件/目录整体复制到目标 Android 仓库根目录（注意它们都是**以点开头的隐藏项**，见下方“复制清单与隐藏目录提醒”）：`AGENTS.md`、`CLAUDE.md`、`GEMINI.md`、`.ai/`（含 `prompts/`、`rules/`、`references/`、`checklists/`）、`.agent/skills/`、`.cursor/`、`.github/`（含 `copilot-instructions.md`），以及 `.workbuddy/skills/`（WorkBuddy 薄壳技能）。
2. 已有配置时合并：如果目标项目已经存在 `project.prompt.md`、`project-rules.md`、`AGENTS.md` 或其他 AI 配置，不要直接覆盖，先对比后把缺失规则增量合并。
3. 保持内核稳定：`common.prompt.md` 和 `common-rules.md` 只放跨项目通用要求，通常不需要为单个项目修改。
4. 特化项目层：优先补充 `.ai/prompts/project.prompt.md` 和 `.ai/rules/project-rules.md` 中的 `Project Overlay` / `Project Facts`，未知项保留 `TBD`，让 AI 通过仓库事实确认后再更新。
5. 补齐参考层：在 `.ai/references/module-map.md` 维护模块职责、允许依赖、禁止依赖、Public Surface Registry 和跨 feature 依赖台账；在 `.ai/references/api-contracts.md` 维护接口、数据库、SDK、埋点和 Deep Link 契约；在 `.ai/references/package-structure.md` 确认分包骨架与项目现状一致。
6. 迁移到具体 AI 工具：按提供商需要把 `AGENTS.md`、`.ai/rules/*.md` 或 `.agent/skills/*` 映射到对应工具的规则、指令或 Skill 机制。
7. 建立更新闭环：在 PR 模板或 Code Review 清单里增加一项：如果项目事实发生变化，必须更新 `.ai/references/` 或 `project-rules.md`。

### 复制清单与隐藏目录提醒

本模板的绝大多数规则与入口都是**以点开头的隐藏文件/目录**（`AGENTS.md` 除外）。压缩、网盘同步、Git、rsync、`cp` 不带 `-a` 等操作时，很容易把这些隐藏项漏掉，导致目标项目“看起来复制了，其实规则没生效”。

**复制前必看清单**（复制到目标 Android 仓库根目录，且必须全部带上）：

| 类型 | 路径 | 作用 | 漏掉的后果 |
| --- | --- | --- | --- |
| 规则入口 | `AGENTS.md` | 所有 AI 工具共读的规则总入口 | 全部 AI 约束失效 |
| 跨工具入口 | `CLAUDE.md` | Claude Code 入口（指向 AGENTS.md） | Claude 不加载规则 |
| 跨工具入口 | `GEMINI.md` | Gemini 入口（指向 AGENTS.md） | Gemini 不加载规则 |
| 规则层 | `.ai/` | `prompts/` `rules/` `references/` `checklists/` | 架构/分包/约束/检查项全部失效 |
| 技能真源 | `.agent/skills/`（13 Android）+ `.agent/skills-generic/`（9 通用） | Android 专属技能 + 跨项目通用技能（与语言/框架无关） | 对应技能失效 |
| Cursor 入口 | `.cursor/` | Cursor 项目规则 `.mdc` | Cursor 不自动加载规则 |
| Copilot 入口 | `.github/` | `copilot-instructions.md` | Copilot 不加载规则 |
| WorkBuddy 技能 | `.workbuddy/skills/` | 23 个薄壳（13 Android + 10 通用），分别跳转 `.agent/skills/` 与 `.agent/skills-generic/` | WorkBuddy 技能不触发 |
| Claude Code 命令 | `.claude/commands/` | 23 个斜杠命令（13 Android + 10 通用） | Claude 命令不可用 |
| Codex 角色 | `agents.toml` | Multi-Agent v2 角色 agent 定义（骨架）+ 10 个通用技能 agent | Codex 角色编排失效 |
| Windsurf 规则 | `.windsurfrules` | 角色→技能映射规则（含通用技能段） | Windsurf 不加载 |
| Aider 配置 | `.aider.conf.yml` | 始终读 AGENTS.md + 技能入口（含通用技能映射） | Aider 不读规则 |
| 内核方法论 | `AI-Native-Engineering-Workflow.md` 等 4 个根文档 | 方法论文档 / 跨工具接入 / OpenSpec 模板 / 内核 AGENTS 模板 | 不影响运行，但失去内核层文档 |
| 通用 AGENTS 模板 | `AGENTS.generic-template.md` | **非 Android 项目**复制改名 `AGENTS.md` 即用 | 非 Android 项目无规则入口 |
| OpenSpec 模板 | `openspec/template/` | 任意项目初始化规格时复制（8 个模板文件） | 需从零写规格模板 |

**安全复制建议**：

- 用保留隐藏项的命令：`cp -a AIWorkflow/. /path/to/target/` 或 `rsync -a --include='.*' AIWorkflow/ /path/to/target/`。
- 复制后核对：在目标仓库根目录执行 `ls -a`，确认上述以 `.` 开头的目录都在；尤其确认 `.workbuddy/skills/` 下 23 个目录齐全（13 Android + 10 通用）。
- Git：这些隐藏目录默认会被跟踪（除非 `.gitignore` 显式忽略）；复制前检查目标项目的 `.gitignore`，避免误忽略 `.ai/`、`.agent/`、`.workbuddy/`。
- `.agent/skills/`（Android）与 `.agent/skills-generic/`（通用）是技能唯一真源，`.workbuddy/skills/` 仅作薄壳入口；两份不要各自维护，改流程只改 `.agent/skills*/` 即可。

### 直接复制后的最小调整

复制到一个新 Android 项目后，最少只需要改这些内容即可开始使用：

- `.ai/prompts/project.prompt.md`：填写项目名、仓库路径、业务背景、主要入口、常用验证命令。
- `.ai/rules/project-rules.md`：填写包名、技术栈、核心模块边界、依赖管理方式、不可违反的项目约束。
- `.ai/references/module-map.md`：根据 `settings.gradle(.kts)` 和模块 `build.gradle(.kts)` 记录模块职责。
- `.ai/references/conventions.md`：记录项目已有命名、资源、测试、日志、异常处理约定。
- `.ai/rules/project-rules.md` 的 `Package Structure Overlay`：填写当前模块化阶段、feature 清单、跨 feature 通信机制和分包校验手段。

对于类似 AndroidToolkit 这类已经存在 `project-rules.md` 的项目，建议把 AIWorkflow 的 `project-rules.md` 当作“检查清单”和“缺口补全来源”，只合并缺少的章节，不覆盖原有真实项目规则。

### 非 Android 项目的最小调整（启用对应能力包）

若目标仓库不是 Android 项目（后端 / 前端 / iOS / 数据 / 基础设施等），**内核照旧加载**，改用对应**能力包**而非 android 包：

- 复制 `AGENTS.generic-template.md` 并改名为 `AGENTS.md`，把 `[TBD]` 替换为项目真实信息（技术栈、构建、测试、部署、架构规则）。
- 复制 `openspec/template/` 到目标仓库（可改名 `openspec/` 或 `specs/`），作为规格起点。
- 复制 `.agent/skills-generic/` 与 `.workbuddy/skills/`（含 10 个通用薄壳技能）。
- 桥接文件（`.cursor/` `.claude/commands/` `agents.toml` `.windsurfrules` `.aider.conf.yml`）已在当前仓库由 `gen_bridges.py` 生成好；搬到新仓库后重跑脚本即可按现有 `.agent/skills*/` 重新生成。
- 推荐技能链：`task-router → requirement-analysis → openspec → task-breakdown → implementation → testing → review → release → learning`。
- 该栈若还没有 pack，按 `使用教程.md` 17.5 的八步新建 `.agent/skills-<stack>/`；边界判据见 `.ai/references/packs.md`。

## 两条控制轴（谁决定流程强度、谁决定人工深度）

本模板用**两条正交的轴**决定一次任务该被怎样执行：

| 轴 | 回答的问题 | 工件 | 输出 |
| --- | --- | --- | --- |
| **任务暴露度** | 这个任务值得多强的流程 | `project-profile.yml` + `.ai/references/task-router.md` | 车道（Simple / Normal / Complex）+ `verification_level` |
| **执行者可信度** | 这个执行者值得多强的信任，人工必须介入多深 | `model-profile.yml` + `.ai/references/model-capability.md` | `trust` + `oversight`（OV0–OV3+）+ `human_gates` |

两轴相乘得监督级别。**Strict 验证 + OV0 是可能的**（高风险任务 + 已探测可信的执行者，仍需人工在完成后审 diff）——验证强度与人工介入方式是两个独立变量。

三条不可违背的纪律：

1. **模型不得自评能力**——评级只能来自本项目探测（`probe`）、人工声明（`declaration`）或外部榜单先验（封顶 `medium`）；自述不属于任何一级。
2. **可信度是六条轴、不是标量**——`trust = min(stressed_axes)`，取最弱一环；六轴中只有三条能被公开榜单覆盖。
3. **棘轮单向 + 硬地板**——异常自动升 OV，降 OV 需新探测证据 + 人类显式操作；人工审批 7 项与 stop condition 至少 OV2，**可信度不能解锁不可逆操作**。

榜单同步：

```bash
python .ai/scripts/model_sync.py            # 抓榜单 → 生成 .ai/model-catalog.yml（建议 7 天一次）
python .ai/scripts/model_sync.py --check    # 只看摘要，不写文件
python .ai/scripts/model_sync.py --offline  # 内网 / 离线：只用 .ai/model-benchmarks.local.yml
```

榜单只覆盖 `stack_correctness` / `long_context_topology` / `tool_loop` 三条轴，且多为自报，因此**只能是先验**。完整口径见 `.ai/references/model-capability.md`，实操见 `使用教程.md` 第 18 节。

## 运行规则

- AI 不得凭空创造接口、字段、导航路由、埋点事件、资源名或模块职责。
- AI 必须把否定词作为硬约束处理，例如：不要、禁止、不能、避免、无需、保持不变、not allowed。
- AI 最终输出必须说明：读了什么、改了什么、如何验证、还剩什么风险。
- 团队仍然负责最终 Review。AI 生成代码不能跳过测试、lint、架构审查和隐私检查。

## 架构决策记录 / Architecture Decision Records

本目录沉淀**已落地**的架构与流程决策，作为后续 AI 任务与人工 Review 的权威依据（避免决策散落在一次性聊天里）。当前记录：

- [MVI 设为默认范式 + 架构自动检测](docs/proposals/mvi-auto-adapter.md)：模块化（PBF）已达标的前提下，把 **MVI 提升为首选范式**（MVVM 兜底），用 `Intent / Processor / Reducer / Effect` 落地"极致单一职责"；新增 `.ai/scripts/detect_arch.py` 按"显式声明 > 源码信号 > 绿地默认 MVI"自动判定项目范式，结果落档 `project-rules.md` 的 `Architecture style = detected:MVI|MVVM`，后续会话直接读取、不重复检测。MVI / MVVM 双模**共享** PBF 模块化、门禁与 stop conditions，仅状态层契约切换；已稳定的 MVVM 老项目不强制重写。
- [引入 Task Router 与风险驱动工作流](docs/proposals/task-router-and-risk-driven-workflow.md)：在七角色编排**之前**补一层**入口分流**——动手前先判 Simple / Normal / Complex、定验证级别（Basic / Standard / Strict）与是否需要 OpenSpec，避免"简单任务过度流程化、复杂任务漏验证"。同时补入证据层级（`Reasoning ≠ Evidence`）、Definition of Done、反模式清单、运行环境层人工审批清单与 Handoff 交接模板；不改既有技能层（13 Android + 9 通用）与三道门禁。
- [全栈扩展采用「内核 + 能力包」组合式](docs/proposals/full-stack-composable-workflow.md)：把流程扩到 Android 之外时**不分叉 N 份模板**，而是"1 内核 + N 能力包 + 每项目一份薄画像"。判据：能被 ≥2 个栈用到且与框架无关 → 内核；只服务一个栈 → pack（`.agent/skills-<stack>/`）。新增 `project-profile.yml`（`stacks` 为唯一开关）、`.ai/scripts/detect_stack.py`（探测，只读）、`gen_bridges.py`（按画像条件生成 + 剪除停用 pack 的残留桥接），Task Router 增加"读画像 → 定 pack"第 0 步。下一个能力包：`skills-web`。
- [引入「执行者能力 → 监督级别」第二条控制轴](docs/proposals/model-capability-oversight.md)：在任务轴之外补**执行者可信度**轴，两轴相乘得监督级别 OV0–OV3+（事后抽检 / 计划门 / 步门 / 小步门 / 人类先定边界）。核心纪律：**模型不得自评能力**（否则高估自己的模型会自我放行）；可信度分**六轴**且 `trust = min(stressed_axes)`；**棘轮单向**（异常自动升 OV，降需新探测证据 + 人类操作）；**硬地板**（7 项人工审批与 stop condition 至少 OV2，可信度不能解锁不可逆操作）。外部榜单经 `.ai/model-sources.yml` 登记、由 `.ai/scripts/model_sync.py` 按 7 天周期同步为 `.ai/model-catalog.yml`，用**百分位**（非绝对分数）折算、**自报来源封顶 medium**；榜单只覆盖六轴中的三条，故只能是先验。
