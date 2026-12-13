# AIWorkflow

AIWorkflow 是一套可跨 AI 工具复用的软件工程工作流模板（以 Android 为主要示例栈）。它不是某一个 AI 工具的专属配置，而是一套可以被 Gemini in Android Studio、Codex、Claude Code、Cursor、Qoder、Copilot Agent、WorkBuddy 或企业内部模型网关共同引用的工程资产。

核心目标：把项目知识沉淀到版本化文件里，而不是散落在一次性聊天记录里。

## 唯一复制单元：`.ai/`

**整套工作流都在 `.ai/` 里** —— 规则层、事实参考层、技能真源、项目画像、脚本、文档。把 `.ai/` 整个复制到目标项目根，再补一个根级 `AGENTS.md`，即完成接入。

项目根只会多出「工具强制路径」的那几项，而**工具范围由画像的 `tools` 控制**，所以只用一个工具时，根目录新增的条目数可以少到 1 项：

| 画像 | 项目根新增 | 根目录条目（不含 `.gitignore`） |
| --- | --- | --- |
| `tools: [workbuddy]` | `.workbuddy/` | 4 |
| `tools: [cursor, claude]` | `.cursor/`、`.claude/`、`CLAUDE.md` | 5 |
| 全部 8 个工具 | 8 项工具产物 | 12 |

完整说明：**[`.ai/README.md`](.ai/README.md)**。

```bash
cp -a .ai /path/to/your-project/.ai                   # 1) 复制工作流包
cp .ai/AGENTS.generic-template.md /path/to/AGENTS.md   # 2) 建规则入口（Android 项目可用本仓库 AGENTS.md 起步）
python .ai/scripts/detect_stack.py .                   # 3) 探测技术栈 → 人工确认后写入 .ai/project/project-profile.yml
python .ai/scripts/gen_bridges.py                      # 4) 按画像生成桥接
```

流程上以 **Task Router 分流为先**：动手前先判 Simple / Normal / Complex，再决定是否需要规格与用多强的验证；只有 Complex 车道才进入七角色编排。见[任务分流](#任务分流先定流程强度再动手--task-router)。

代码组织层面统一采用 **Package By Feature (PBF)**：顶层按业务功能切分，层次结构存在于 feature 内部，配合 `internal` 可见性与 api/impl 模块拆分，让功能模块在编译期就相互隔离。规则见 [`.ai/project/references/package-structure.md`](.ai/project/references/package-structure.md)。

实操步骤（复制 → 校准画像 → 用 AI 补 TBD → 跑需求 → 进入编排）见 [`.ai/docs/使用教程.md`](.ai/docs/使用教程.md)。

## 目录结构

```text
AIWorkflow/
├── README.md                       # 本文件（模板仓库门面）
├── AGENTS.md                       # ★ 规则总入口（所有 AI 工具共读）——唯一的必需根文件
├── .gitignore
├── .ai/                            # ★★ 唯一复制单元（见 .ai/README.md）
│   ├── README.md                   # 工作流包自述：30 秒接入 + 目录导览 + 改动纪律
│   ├── project-profile.yml         # ★ 项目画像：stacks（加载哪些能力包）+ tools（生成哪些桥接）
│   ├── model-profile.yml           # ★ 执行者能力档案：六轴评级 / 探测证据 / incidents（决定监督级别 OV）
│   ├── AGENTS.generic-template.md  # 非 Android 项目的 AGENTS.md 填空模板（改名即用）
│   ├── rules/
│   │   ├── common-rules.md         # 跨项目通用约束（内核，通常不改）
│   │   └── project-rules.md        # 项目特化约束 + Project Overlay
│   ├── references/                 # 事实参考层 + 内核规范
│   │   ├── architecture.md  package-structure.md  module-map.md  key-classes.md
│   │   ├── api-contracts.md  conventions.md  obfuscation.md  android-kotlin-defaults.md
│   │   ├── orchestration-contract.md   # 子 agent 任务契约（brief/deliverable/report）
│   │   ├── goal-brief.md               # ★ 目标准入（七字段 + 八类场景模板 + 变体速查）
│   │   ├── spec-inputs.md              # ★ 规格输入（PRD + 交互图 + UI 稿 → 可执行规格 + 缺口清单）
│   │   ├── task-router.md              # 任务分流（Simple/Normal/Complex + 验证级别 + OpenSpec 判据）
│   │   ├── verification-standard.md    # 三级验证 + 证据层级 + Definition of Done + 汇报模板
│   │   ├── anti-patterns.md            # 反模式 + 人工审批清单 + Git 安全
│   │   ├── handoff-template.md         # 未完成任务时的交接工件
│   │   ├── prompt-templates.md         # Router / 标准 / 复杂任务 / Bugfix / Review prompt
│   │   ├── packs.md                    # ★ 内核与能力包边界 + tools 与根目录收敛 + 新增 pack 步骤
│   │   ├── model-capability.md         # ★ 模型能力六轴 + 监督级别 OV0–OV3+ + 棘轮规则
│   │   ├── tool-compatibility.md       # ★ 跨工具兼容性矩阵（各工具接入方式与触发域）
│   │   └── role-first-example.md       # role-first 实例（登录流程 epic 拆分样例）
│   ├── checklists/
│   │   ├── self-review.md
│   │   └── pr-review.md
│   ├── prompts/
│   │   ├── common.prompt.md
│   │   └── project.prompt.md
│   ├── skills/                     # ★ 技能真源（唯一）
│   │   ├── kernel/                 # 内核技能 11 个（跨项目，始终加载）
│   │   │   ├── task-router/        # ★ 任务分流：读画像 → 车道 + 验证级别 + 监督级别
│   │   │   ├── requirement-analysis/  openspec/  task-breakdown/  implementation/
│   │   │   ├── testing/  review/  debug/  release/  learning/
│   │   └── packs/
│   │       └── android/            # android 能力包 13 技能
│   │           ├── android-requirements/     # 需求分析（规格驱动）
│   │           ├── android-architecture/     # 设计、模块边界、技术选型
│   │           ├── android-feature-dev/  android-ui-platform/  android-data-network/
│   │           ├── android-refactor/  android-bugfix/
│   │           ├── android-test-gen/  android-e2e-acceptance/
│   │           ├── android-quality-release/  android-security/  android-performance/
│   │           └── android-orchestrator/     # 主 agent 编排层（拆分+派发+汇总+门禁）
│   ├── bridges/                    # 手写桥接源（脚本复制到项目根，勿直接改根目录产物）
│   │   ├── workbuddy/<skill>/SKILL.md   # 23 个 WorkBuddy 薄壳（含人工打磨的中文触发描述）
│   │   └── cursor/android-ai-agent.mdc  # Cursor 手写规则
│   ├── scripts/
│   │   ├── detect_arch.py          # 探测 MVI / MVVM（Android）
│   │   ├── detect_stack.py         # ★ 探测技术栈，产出画像 stacks 建议（只读）
│   │   ├── model_sync.py           # ★ 同步公开榜单，产出 model-catalog.yml（先验）
│   │   ├── gen_bridges.py          # ★ 按 stacks + tools 生成桥接 + 剪除出范围的残留
│   │   └── zh_primary.py           # 中文优先校验
│   ├── openspec/template/          # 8 个规格模板（context/proposal/design/api/data-model/test-plan/tasks/review）
│   ├── specs/<feature>/            # ★ 运行时生成（android-requirements）；内核等价路径为 openspec/<feature>/
│   ├── model-sources.yml           # 榜单源登记 + 榜单指标 → 能力轴折算表
│   ├── model-benchmarks.local.yml  # 离线 / 手工基准覆盖（内网可用）
│   ├── model-catalog.yml           # ★ 自动生成：外部榜单先验目录（7 天周期刷新，勿手工编辑）
│   └── docs/
│       ├── 使用教程.md              # 完整实操教程（18 节 + 附录 A 速查卡）
│       ├── AI-Native-Engineering-Workflow.md  # 方法论文档（总纲）
│       ├── AI-IDE-Integration.md              # 跨工具接入与推荐仓库布局
│       ├── OpenSpec-Feature-Template.md       # OpenSpec 单 feature 工件模板说明
│       └── proposals/                         # 架构决策记录（ADR）
│
│   ↓ 以下为「工具桥接产物」：由 gen_bridges.py 按画像 tools 生成，只存在启用的工具
├── CLAUDE.md                       # Claude Code 入口（tools 含 claude）
├── GEMINI.md                       # Gemini 入口（tools 含 gemini）
├── agents.toml                     # Codex Multi-Agent v2 角色 agent（tools 含 codex）
├── .windsurfrules                  # Windsurf 规则（tools 含 windsurf）
├── .aider.conf.yml                 # Aider 配置（tools 含 aider）
├── .cursor/rules/                  # Cursor 项目规则（tools 含 cursor）
├── .claude/commands/               # Claude Code 斜杠命令（tools 含 claude）
├── .github/copilot-instructions.md # GitHub Copilot 入口（tools 含 copilot）
└── .workbuddy/skills/              # WorkBuddy 薄壳（tools 含 workbuddy）
```

> 本模板仓库自身把 `tools` 设为全部 8 个，用于演示与验证每个生成器；**真实项目应只保留用到的工具**（见 [`.ai/references/packs.md`](.ai/references/packs.md) 第 7.1 节）。

## 内核层 / Kernel Layer

本仓库原本是一套 **Android 专属** 的 AI 工作流（13 个 Android 技能 + 事实参考层）。压缩包 `AI_Native_Engineering_Workflow_Package.zip` 提供的是同一套理念的**通用方法论与跨项目技能骨架**，现已构成**内核层**：与语言 / 框架无关、始终加载。技术栈专属的部分则是**能力包**，按项目画像条件加载（见[全栈扩展](#全栈扩展内核--能力包--kernel--packs)）。

> 术语说明：本文件早期把这一层称作"通用层 / Generic Layer"。引入「内核 + 能力包」模型后统一改称**内核（kernel）**；"通用"一词只在与"栈专属"对照时作为形容词使用。

### 内核层文件

| 文件 / 目录 | 来源 | 作用 |
| --- | --- | --- |
| `.ai/docs/AI-Native-Engineering-Workflow.md` | 压缩包 | 方法论文档（总纲）：8 阶段生命周期与核心原则 |
| `.ai/docs/AI-IDE-Integration.md` | 压缩包 | 跨工具接入方式 + 推荐仓库布局（Codex / Claude Code / Continue） |
| `.ai/docs/OpenSpec-Feature-Template.md` | 压缩包 | OpenSpec 单 feature 工件模板说明 |
| `.ai/AGENTS.generic-template.md` | 压缩包 | 内核版 `AGENTS.md` 填空模板（非 Android 项目复制改名即用） |
| `.ai/openspec/template/` | 由模板实例化 | 8 个可直接复制的规格模板 |
| `.ai/skills/kernel/` | 压缩包 `.agents-skills-template.md` + 本次整合 | **11 个内核技能真源**（与语言/框架无关，始终加载） |
| `.ai/bridges/workbuddy/<kernel>/` | 本次新增 | 内核技能的 WorkBuddy 薄壳源（脚本复制到 `.workbuddy/skills/`） |

### 内核技能链（任意项目可直接用）

```
task-router → requirement-analysis → openspec → task-breakdown → implementation
            → testing → review → release → learning
```

每个技能都是完整的 `SKILL.md`（含触发时机 / 工作流 / 输入 / 输出 / 硬约束 / 相关技能），并被 `gen_bridges.py` 自动桥接到各启用的工具，与 Android 技能走同一套"改技能 → 重跑脚本刷新桥接"的机制。

### 与 Android 层的关系

- **Android 项目**：启用 `stacks: [android]`，得到 13 个 Android 技能 + 七角色编排（`android-orchestrator`）+ 事实参考层。
- **非 Android 项目**：改用 `.ai/AGENTS.generic-template.md` 作为 `AGENTS.md` 起点，`stacks` 换成对应能力包，即获得一套跨项目 AI 工作流。
- **同一份理念，两种专精**：规格驱动、角色门禁、知识沉淀的原则不变；只是 Android 层把"角色"进一步细化为产品 / 架构 / 开发 / 测试 / 发布 / 安全 / 性能七类并加了 stop condition 门禁。

### 提效要点

1. **复用而非重写**：内核技能与 Android 技能共享同一调度入口与桥接机制，新增一种项目类型只需补"能力包"，不必重建整套流程。
2. **规格即真相**：所有实现先有 `.ai/openspec/<feature>/` 或 `.ai/specs/<feature>/`，避免 AI 直接由需求跳到代码。
3. **一处维护**：技能真源只在 `.ai/skills/**`，薄壳与各工具桥接由脚本产出，避免多份内容漂移。

## 任务分流：先定流程强度，再动手 / Task Router

在七角色编排**之前**，增加一道**分流决策**：动手前先判断"本任务该用多强的工程流程"，避免两种典型失败——简单任务被过度流程化（Too much ceremony），复杂任务被轻率跳过（漏需求、无验证）。

| 车道 | 判据 | 走法 |
| --- | --- | --- |
| **Simple** | 单/少量文件、需求明确、不改架构、低风险 | 直接执行：Inspect → Implement → Test → Verify（**Basic** 验证） |
| **Normal** | 多文件、需 exploration、需测试、可能有 design decision | 按需选 1-3 个专家技能；歧义先澄清；必要时 OpenSpec（**Standard** 验证） |
| **Complex** | 跨模块、architecture change、migration、高风险、多阶段 | 交给 `android-orchestrator` 走完整七角色流水线（**Strict** 验证） |

- 判据与 `task_router` YAML 输出 schema：`.ai/references/task-router.md`；可触发技能：`.ai/skills/kernel/task-router/`（WorkBuddy 等工具可用 `/task-router`）。
- **目标怎么写才能被准确理解**（七字段 + 四类场景模板与样例）：`.ai/references/goal-brief.md`。
- 验证强度分级（Basic / Standard / Strict）、证据层级（`Reasoning ≠ Evidence`）、Definition of Done、统一汇报模板：`.ai/references/verification-standard.md`。
- 不做什么（反模式）、运行环境层的人工审批清单、Git 危险操作：`.ai/references/anti-patterns.md`。
- 未完成任务时的交接工件：`.ai/references/handoff-template.md`；可复制的 prompt：`.ai/references/prompt-templates.md`。
- **完整实操教程**：[`.ai/docs/使用教程.md` 第 15 节](.ai/docs/使用教程.md)（三条车道怎么走、怎么跑 Router、分流示例、验证分级、DoD 与汇报、反模式与审批、Handoff、自检清单）＋ [附录 A 速查卡](.ai/docs/使用教程.md)。

> 三条最重要的纪律：**1) 不要过度流程化；2) 不要无证据宣称完成；3) 风险越高，工程纪律越强。**

## 全栈扩展：内核 + 能力包 / Kernel + Packs

要把这套流程用到 Android 之外（后端 / Web / Native / CI-CD / 数据…），**不要按项目类型复制出 N 份模板**——那会导致"改一次内核要同步 N 份"的规则漂移。正确做法是**一份内核 + 若干能力包 + 每个项目一份薄画像**，按项目声明的技术栈**条件加载**。

| 层 | 内容 | 加载策略 |
| --- | --- | --- |
| **内核** | `.ai/skills/kernel/`、`.ai/rules/`、`.ai/references/`、`AGENTS.md` | 始终加载 |
| **能力包** | `.ai/skills/packs/android/`（android）、`.ai/skills/packs/<stack>/`（新） | 仅加载 `stacks` 中声明的 |
| **项目画像** | `.ai/project/project-profile.yml` + `AGENTS.md` 的 Project Overlay + `.ai/references/` 事实 | 每个项目一份，薄 |

**唯一判据**：能被 ≥2 个技术栈用到、且与框架/语言无关 → 进内核；只服务一个栈 → 做能力包。

已规划/已有的能力包：`android`（现有 13 技能）、`web`、`backend`、`native`、`cicd`。pack 应随真实项目增量补齐，**不要提前建空 pack**。

工作方式：

```bash
# 1) 目标项目（或模板仓库）先探测技术栈
python .ai/scripts/detect_stack.py .        # 输出 detected:android,native + 证据
# 2) 人工确认后写入 .ai/project/project-profile.yml 的 stacks，并更新 last_verified
# 3) 按画像生成桥接（内核 + 已启用 pack + 已启用 tools；自动剪除出范围的残留）
python .ai/scripts/gen_bridges.py
```

- 边界判据、目录约定、`tools` 与根目录收敛、新增 pack 步骤、五个坑：`.ai/references/packs.md`
- 画像字段与最小 YAML 子集：`.ai/project/project-profile.yml` 注释 + `packs.md` 第 6 节
- Task Router 第 0 步即"读画像 → 定 pack / 定工具范围"：`.ai/references/task-router.md`
- 完整教程：`.ai/docs/使用教程.md` 第 17 节

> 何时才该真的分叉成独立仓库（某栈规则淹没内核 / 团队与许可证边界不同 / 发布节奏差异极大）见 `packs.md` 第 10 节。

## 整体流程（编排模式）

推荐以编排模式跑完整开发流程（需求 → 设计 → 实现 → 验证 → 交付），大任务由 `android-orchestrator` 主 agent 统一编排。**进入编排前先跑 `task-router` 分流**：Simple / Normal 走轻量车道，不进入以下编排；只有 Complex 才继续。

0. **需求与规格（android-requirements）**：把 PRD/截图/Figma/用户故事等多模态输入，整理为 `.ai/specs/<feature>/` 下的 brief → requirements（EARS 验收标准）→ design → tasks，并生成 需求→模块→测试 追溯矩阵。这是所有后续子任务的真相来源。
1. **编排与拆分（android-orchestrator）**：大任务按「先定角色、再定技能」（role-first）拆为原子子任务，每个子任务带 `role` 字段，派发给对应资深角色的最合适 specialist skill / 子 agent，携带 scope + 验收标准 + 约束 + 上下文引用（契约见 `.ai/references/orchestration-contract.md`）。
2. **上下文加载**：子 agent 必须先阅读 `AGENTS.md`、相关 `rules`、`references` 和目标模块代码，再开始设计。
3. **技术设计**：子 agent 输出简短实现计划，列出预计修改文件，并说明模块边界、依赖或业务风险。
4. **开发实现**：按小步垂直切片推进，优先完成 `UI State`、`ViewModel`、`Domain/UseCase`、`Data/Repository`、测试。
5. **自查闭环**：子 agent 按 `.ai/checklists/self-review.md` 检查生成代码，并返回契约规定的 deliverable（非自由文本）。
6. **验证执行（android-e2e-acceptance）**：分层验证——单元/Robolectric、集成、功能/E2E（Espresso/Maestro）、真机/设备云（Firebase Test Lab Robo、BrowserStack 等）、视觉回归、性能（Android Profiler）；涉及设备能力补充真机/模拟器验证；每条验收标准映射到测试。
7. **汇总与门禁（android-orchestrator）**：主 agent 聚合子 agent deliverable，中心化检查 PBF/module-map 违规、混淆 `@Keep`、重复实现，按门禁清单核对；任一未过则回到 spec/design。
8. **PR 交付**：AI 按 `.ai/checklists/pr-review.md` 生成变更摘要、测试证据、风险和回滚说明。
9. **知识沉淀**：当实现改变项目事实时，更新 `module-map.md`、`api-contracts.md`、`conventions.md`，以及新增的 `.ai/specs/<feature>/`。

## AI 提供商适配

这套目录的设计原则是"同一份项目知识，多种 AI 工具读取"。不同提供商只需要适配文件名、加载方式或工具入口——**并且只为自己实际使用的工具生成桥接**。

| 提供商 | 适配方式 | 画像 `tools` 取值 |
| --- | --- | --- |
| WorkBuddy | 读仓库根 `AGENTS.md`；技能经 `.workbuddy/skills/` 薄壳进入 `.ai/skills/**` 真源 | `workbuddy` |
| Claude Code | `CLAUDE.md` 作索引 + `.claude/commands/` 斜杠命令 | `claude` |
| Cursor | `.cursor/rules/*.mdc`（`globs` 自动挂载 + 只引用不内联） | `cursor` |
| Codex CLI | `agents.toml` 定义 role agent（Multi-Agent v2） | `codex` |
| Gemini (CLI / in Android Studio) | `GEMINI.md` 索引；Agent Mode 下要求先读引用文件 | `gemini` |
| GitHub Copilot Agent | `.github/copilot-instructions.md` 固定引用技能路径 | `copilot` |
| Windsurf | `.windsurfrules` 角色→技能映射 | `windsurf` |
| Aider | `.aider.conf.yml` 的 `read:` + 对话中 `@` 引用 | `aider` |
| Qoder / 企业内部模型网关 | 读 `AGENTS.md`；按该工具机制映射 `.ai/skills/**`，无需生成桥接 | —（不填） |

> 七类资深角色模型写在 `AGENTS.md`，各工具的"生效范围"与接桥方式见 [`.ai/references/tool-compatibility.md`](.ai/references/tool-compatibility.md)：规则层全工具通用；**按角色触发技能**靠 `AGENTS.md` 路由表 + 各工具原生接桥，仅"运行时自动 spawn 子 agent"因工具而异；门禁（`role_signoff`）为契约约束，任意读 AGENTS.md 的工具都应遵循。role-first 落地样例见 [`.ai/project/references/role-first-example.md`](.ai/project/references/role-first-example.md)。

### 已生成的桥接文件 / Generated Bridge Files

桥接由 `.ai/scripts/gen_bridges.py` 生成，技能或画像更新后重跑刷新。本模板仓库启用了全部 8 个工具（共 77 个桥接文件）：

| 工具 | 桥接文件 | 触发方式 |
| --- | --- | --- |
| WorkBuddy | `.workbuddy/skills/<skill>/SKILL.md`（13 Android + 10 内核 = 23 个薄壳） | 技能按描述自动触发；源在 `.ai/bridges/workbuddy/` |
| Cursor | `.cursor/rules/<skill>.mdc`（23 个）+ `android-role-routing.mdc` + `android-ai-agent.mdc` | 编辑 Android 文件时按角色自动加载；内核技能按需加载 |
| Claude Code | `.claude/commands/<skill>.md`（23 个）+ `CLAUDE.md` | 斜杠命令 `/android-security`、`/requirement-analysis` |
| Codex CLI | `agents.toml`（18 个 `[agents.*]`） | Multi-Agent v2 角色 agent + 11 个内核技能 agent |
| Windsurf | `.windsurfrules` | 规则自动加载（含内核技能段） |
| Aider | `.aider.conf.yml` | 始终读 AGENTS.md + `@` 引用技能 |
| GitHub Copilot | `.github/copilot-instructions.md` | 仓库 instructions 自动加载 |
| Gemini | `GEMINI.md` | Gemini 入口自动加载 |

两类桥接的差别，以及"手写源必须放 `.ai/bridges/`"的纪律，见 [`.ai/README.md`](.ai/README.md) 第 4 节。

模型选择建议：

- 需求拆解、架构审查、复杂 bug：使用推理能力最强的模型。
- 样板代码、测试补齐、文档整理、小型重构：使用更快或成本更低的模型。
- 隐私敏感代码：使用企业版端点、本地模型或已审批的内部模型网关。
- 长任务：要求 AI 先输出计划，再分阶段给出验证结果。

## 编排与多工具协同 / Orchestration & Multi-Tool Collaboration

本模板默认"同一份项目知识，多种 AI 工具读取"。在 2026 的主流用法里，这进一步升级为"可协同、可编排"：

- **编排层**：`android-orchestrator` 作为主 agent，把大型/跨模块/跨 feature 任务拆为原子子任务，按契约（`.ai/references/orchestration-contract.md`）派发给各 specialist skill，再汇总成统一报告与门禁结论。
- **需求先行**：先用 `android-requirements` 产出规格驱动的 `.ai/specs/<feature>/`（brief/requirements/design/tasks/traceability），作为所有子任务的真相来源与"完成"定义。
- **端到端验证**：`android-e2e-acceptance` 提供分层测试策略与 agentic QA 闭环（Maestro MCP / Appium MCP 在模拟器上自写自跑自纠，Firebase Test Lab Robo 做发布前广覆盖），把每条验收标准映射到测试。
- **多工具各司其职**：同一份 `AGENTS.md` + `.ai/` 被不同工具读取；编排时按子任务难度选模型，但产物（spec、deliverable、报告）格式统一，可跨工具汇总。
- **七类资深角色**：编排按「产品 → 架构 → 开发 → 测试 →（发布 / 安全 / 性能）」的协作链拆分与签收。测试独立签收质量（质量否决权），安全与性能设门禁（高危 / 超预算一票否决）。
- **人在回路**：所有 `AGENTS.md` stop condition（新 public API、跨 feature 依赖、`:core:*` 下沉、schema/route/DI 变更等）一律上报人类决策，不交由子 agent 自行批准。

> 这把原"各自独立读、各自跑"的多工具模式，升级为"共享知识 + 统一契约 + 主 agent 编排 + 人在回路"的工程流水线。

## 接入步骤

推荐把本项目当成"可直接复制的基线工作流包 + 项目特化叠加层"使用。

1. **复制工作流包**：`cp -a .ai <目标项目>/.ai`（在本仓库根目录执行）。只要带上 `.ai/`，规则层、技能真源、画像、脚本、文档、规格模板就都在了。
2. **建规则入口**：`cp .ai/AGENTS.generic-template.md AGENTS.md`（Android 项目可直接用本仓库 `AGENTS.md` 作起点），把 `[TBD]` / 项目事实改成本仓库真实情况。
3. **定画像**：跑 `python .ai/scripts/detect_stack.py .` 探测技术栈，人工确认后写入 `.ai/project/project-profile.yml` 的 `stacks`；再按实际使用的工具填 `tools`（**别全开**）。
4. **已生成桥接时合并**：若目标项目已有 `AGENTS.md`、`.cursor/rules/`、`.claude/` 等配置，不要直接覆盖，先对比后增量合并。
5. **保持内核稳定**：`.ai/rules/common-rules.md`、`.ai/prompts/common.prompt.md`、`.ai/skills/kernel/**` 是跨项目通用的，通常不需要为单个项目修改。
6. **特化项目层**：补齐 `.ai/project/prompts/project.prompt.md` 与 `.ai/project/rules/project-rules.md` 的 `Project Overlay` / `Project Facts`；未知项保留 `TBD`，让 AI 通过仓库事实确认后更新。
7. **补齐参考层**：在 `.ai/project/references/module-map.md` 维护模块职责与 Public Surface Registry；在 `.ai/project/references/api-contracts.md` 维护接口 / 数据库 / SDK / 埋点 / Deep Link 契约；在 `.ai/project/references/package-structure.md` 确认分包骨架与现状一致。
8. **生成桥接**：`python .ai/scripts/gen_bridges.py`，确认首行显示预期的 `profile: stacks = [...]` 与 `tools: [...]`。
9. **建立更新闭环**：在 PR 模板或 Code Review 清单里增加一项——项目事实变化必须更新 `.ai/references/` 或 `.ai/project/rules/project-rules.md`。

### 复制清单

只需要两项，且都不容易漏：

| 必需项 | 作用 | 漏掉的后果 |
| --- | --- | --- |
| `.ai/` | 整套工作流（规则 / 参考 / 技能 / 画像 / 脚本 / 文档） | 全部 AI 约束与技能失效 |
| `AGENTS.md` | 所有 AI 工具共读的规则总入口 | 工具不知道有这套流程 |

**注意**：`.ai/` 是以点开头的隐藏目录，`cp` / 压缩 / 网盘同步时容易漏。用 `cp -a`（保留隐藏项）或 `rsync -a`，复制后在目标项目执行 `ls -a` 核对。

若同时要带工具桥接，**不需要手工复制**——在目标项目跑一次 `gen_bridges.py` 就会按 `tools` 生成。项目根的 `.cursor/` `.claude/` `.github/` `.workbuddy/` 等都是产物，不必随之搬运（也不需要"记得带上隐藏目录"）。

`.ai/skills/**` 是技能唯一真源；`.ai/bridges/` 是手写桥接源；根目录的工具目录都是脚本产物。**三者不要各自维护**——改流程只改 `.ai/skills/**`，改手写桥接只改 `.ai/bridges/**`，然后重跑脚本。

### 直接复制后的最小调整

复制到一个新 Android 项目后，最少只需要改这些内容即可开始使用：

- `.ai/project/project-profile.yml`：`stacks`（技术栈）与 `tools`（实际使用的 AI 工具）。
- `.ai/project/prompts/project.prompt.md`：项目名、仓库路径、业务背景、主要入口、常用验证命令。
- `.ai/project/rules/project-rules.md`：包名、技术栈、核心模块边界、依赖管理方式、不可违反的项目约束。
- `.ai/project/references/module-map.md`：根据 `settings.gradle(.kts)` 与模块 `build.gradle(.kts)` 记录模块职责。
- `.ai/project/references/conventions.md`：项目已有命名、资源、测试、日志、异常处理约定。
- `.ai/project/rules/project-rules.md` 的 `Package Structure Overlay`：当前模块化阶段、feature 清单、跨 feature 通信机制、分包校验手段。

对于类似 AndroidToolkit 这类已经存在 `project-rules.md` 的项目，建议把 AIWorkflow 的 `project-rules.md` 当作"检查清单"和"缺口补全来源"，只合并缺少的章节，不覆盖原有真实项目规则。

### 非 Android 项目的最小调整（启用对应能力包）

若目标仓库不是 Android 项目（后端 / 前端 / iOS / 数据 / 基础设施等），**内核照旧加载**，改用对应**能力包**而非 android 包：

- 复制 `.ai/AGENTS.generic-template.md` 并改名为 `AGENTS.md`，把 `[TBD]` 替换为项目真实信息（技术栈、构建、测试、部署、架构规则）。
- 把 `.ai/project/project-profile.yml` 的 `stacks` 改为目标栈（如 `[backend]`），`tools` 填实际使用的工具。
- 规格以 `.ai/openspec/template/` 为模板就地实例化到 `.ai/openspec/<feature>/`（内核路径）或 `.ai/specs/<feature>/`（android 路径），**不再需要往项目根复制规格目录**。
- 桥接由 `gen_bridges.py` 按新画像重新生成，无需手工搬运。
- 推荐技能链：`task-router → requirement-analysis → openspec → task-breakdown → implementation → testing → review → release → learning`。
- 该栈若还没有 pack，按 `.ai/references/packs.md` 第 8 节的九步新建 `.ai/skills/packs/<stack>/`。

## 两条控制轴（谁决定流程强度、谁决定人工深度）

本模板用**两条正交的轴**决定一次任务该被怎样执行：

| 轴 | 回答的问题 | 工件 | 输出 |
| --- | --- | --- | --- |
| **任务暴露度** | 这个任务值得多强的流程 | `.ai/project/project-profile.yml` + `.ai/references/task-router.md` | 车道（Simple / Normal / Complex）+ `verification_level` |
| **执行者可信度** | 这个执行者值得多强的信任，人工必须介入多深 | `.ai/project/model-profile.yml` + `.ai/references/model-capability.md` | `trust` + `oversight`（OV0–OV3+）+ `human_gates` |

两轴相乘得监督级别。**Strict 验证 + OV0 是可能的**（高风险任务 + 已探测可信的执行者，仍需人工在完成后审 diff）——验证强度与人工介入方式是两个独立变量。

三条不可违背的纪律：

1. **模型不得自评能力**——评级只能来自本项目探测（`probe`）、人工声明（`declaration`）或外部榜单先验（封顶 `medium`）；自述不属于任何一级。
2. **可信度是六条轴、不是标量**——`trust = min(stressed_axes)`，取最弱一环；六轴中只有三条能被公开榜单覆盖。
3. **棘轮单向 + 硬地板**——异常自动升 OV，降 OV 需新探测证据 + 人类显式操作；人工审批 7 项与 stop condition 至少 OV2，**可信度不能解锁不可逆操作**。

榜单同步：

```bash
python .ai/scripts/model_sync.py            # 抓榜单 → 生成 .ai/model-catalog.yml（建议 7 天一次）
python .ai/scripts/model_sync.py --check    # 只看摘要，不写文件
python .ai/scripts/model_sync.py --offline  # 内网 / 离线：只用 .ai/project/model-benchmarks.local.yml
```

榜单只覆盖 `stack_correctness` / `long_context_topology` / `tool_loop` 三条轴，且多为自报，因此**只能是先验**。完整口径见 `.ai/references/model-capability.md`，实操见 `.ai/docs/使用教程.md` 第 18 节。

## 运行规则

- AI 不得凭空创造接口、字段、导航路由、埋点事件、资源名或模块职责。
- AI 必须把否定词作为硬约束处理，例如：不要、禁止、不能、避免、无需、保持不变、not allowed。
- AI 最终输出必须说明：读了什么、改了什么、如何验证、还剩什么风险。
- 团队仍然负责最终 Review。AI 生成代码不能跳过测试、lint、架构审查和隐私检查。

## 架构决策记录 / Architecture Decision Records

本目录沉淀**已落地**的架构与流程决策，作为后续 AI 任务与人工 Review 的权威依据（避免决策散落在一次性聊天里）。当前记录：

- [把工作流收进 `.ai/` 单一复制单元 + 工具开关](.ai/docs/proposals/consolidate-into-ai-directory.md)：`.agent/skills-generic/` → `.ai/skills/kernel/`、`.agent/skills*/` → `.ai/skills/packs/<stack>/`，画像 / ADR / 教程 / 规格模板 / 方法论文档一并入 `.ai/`，`.agent/` 与根级 `docs/`、`openspec/` 不再存在；新增画像字段 `tools`（缺省＝全开），`gen_bridges.py` 只生成启用工具的桥接并剪除出范围的残留（含空目录）；手写桥接（WorkBuddy 薄壳、Cursor 手写规则）真源移入 `.ai/bridges/`，根目录产物一律由脚本产出。目标：复制 `.ai/` 即接入，项目根只留工具强制路径。后续追加（同文 §6）：**运行时产出也收进 `.ai/`**——内核 `openspec/<feature>/` → `.ai/openspec/<feature>/`、Android `specs/<feature>/` → `.ai/specs/<feature>/`，避免接入后第一次跑需求分析就在项目根冒出规格目录。
- [MVI 设为默认范式 + 架构自动检测](.ai/docs/proposals/mvi-auto-adapter.md)：模块化（PBF）已达标的前提下，把 **MVI 提升为首选范式**（MVVM 兜底），用 `Intent / Processor / Reducer / Effect` 落地"极致单一职责"；新增 `.ai/scripts/detect_arch.py` 按"显式声明 > 源码信号 > 绿地默认 MVI"自动判定项目范式，结果落档 `project-rules.md` 的 `Architecture style = detected:MVI|MVVM`，后续会话直接读取、不重复检测。MVI / MVVM 双模**共享** PBF 模块化、门禁与 stop conditions，仅状态层契约切换；已稳定的 MVVM 老项目不强制重写。
- [引入 Task Router 与风险驱动工作流](.ai/docs/proposals/task-router-and-risk-driven-workflow.md)：在七角色编排**之前**补一层**入口分流**——动手前先判 Simple / Normal / Complex、定验证级别（Basic / Standard / Strict）与是否需要 OpenSpec，避免"简单任务过度流程化、复杂任务漏验证"。同时补入证据层级（`Reasoning ≠ Evidence`）、Definition of Done、反模式清单、运行环境层人工审批清单与 Handoff 交接模板；不改既有技能层与三道门禁。
- [全栈扩展采用「内核 + 能力包」组合式](.ai/docs/proposals/full-stack-composable-workflow.md)：把流程扩到 Android 之外时**不分叉 N 份模板**，而是"1 内核 + N 能力包 + 每项目一份薄画像"。判据：能被 ≥2 个栈用到且与框架无关 → 内核；只服务一个栈 → pack（`.ai/skills/packs/<stack>/`）。新增画像（`stacks` 为加载开关）、`.ai/scripts/detect_stack.py`（探测，只读）、`gen_bridges.py`（按画像条件生成 + 剪除停用 pack 的残留桥接），Task Router 增加"读画像 → 定 pack"第 0 步。下一个能力包：`web`。
- [引入「执行者能力 → 监督级别」第二条控制轴](.ai/docs/proposals/model-capability-oversight.md)：在任务轴之外补**执行者可信度**轴，两轴相乘得监督级别 OV0–OV3+（事后抽检 / 计划门 / 步门 / 小步门 / 人类先定边界）。核心纪律：**模型不得自评能力**（否则高估自己的模型会自我放行）；可信度分**六轴**且 `trust = min(stressed_axes)`；**棘轮单向**（异常自动升 OV，降需新探测证据 + 人类操作）；**硬地板**（7 项人工审批与 stop condition 至少 OV2，可信度不能解锁不可逆操作）。外部榜单经 `.ai/model-sources.yml` 登记、由 `.ai/scripts/model_sync.py` 按 7 天周期同步为 `.ai/model-catalog.yml`，用**百分位**（非绝对分数）折算、**自报来源封顶 medium**；榜单只覆盖六轴中的三条，故只能是先验。
