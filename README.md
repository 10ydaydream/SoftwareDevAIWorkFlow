# AIWorkflow

AIWorkflow 是一套面向 Android 项目的 AI 辅助开发工作流模板。它不是某一个 AI 工具的专属配置，而是一套可以被 Gemini in Android Studio、Codex、Claude、Cursor、Qoder、Copilot Agent 或企业内部模型网关共同引用的工程资产。

核心目标：把项目知识沉淀到版本化文件里，而不是散落在一次性聊天记录里。`AGENTS.md` 作为调度入口，`.ai/rules/` 作为约束层，`.ai/references/` 作为事实参考层，`.agent/skills/` 作为可复用任务流程层。

代码组织层面统一采用 **Package By Feature (PBF)**：顶层按业务功能切分，层次结构存在于 feature 内部，配合 `internal` 可见性与 api/impl 模块拆分，让功能模块在编译期就相互隔离。规则见 [`.ai/references/package-structure.md`](.ai/references/package-structure.md)。

## 目录结构

```text
AIWorkflow/
├── README.md
├── AGENTS.md                      # 规则总入口（所有 AI 工具共读）
├── CLAUDE.md                      # Claude Code 入口（指向 AGENTS.md）
├── GEMINI.md                      # Gemini 入口（指向 AGENTS.md）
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
│   │   ├── api-contracts.md
│   │   ├── conventions.md
│   │   └── obfuscation.md
│   └── checklists/
│       ├── self-review.md
│       └── pr-review.md
├── .agent/                       # 多工具技能真源（Claude/Cursor/Codex/Copilot/Gemini）
│   └── skills/
│       ├── android-architecture/
│       ├── android-bugfix/
│       ├── android-data-network/
│       ├── android-feature-dev/
│       ├── android-quality-release/
│       ├── android-refactor/
│       ├── android-test-gen/
│       └── android-ui-platform/
├── .cursor/                      # Cursor 项目规则入口
│   └── rules/
│       └── android-ai-agent.mdc
├── .github/                      # GitHub Copilot 入口
│   └── copilot-instructions.md
└── .workbuddy/                   # WorkBuddy 技能（薄壳，指向 .agent/skills）
    └── skills/
        ├── android-architecture/     # 薄壳：跳转 .agent/skills/android-architecture
        ├── android-bugfix/           # 薄壳
        ├── android-data-network/     # 薄壳
        ├── android-feature-dev/      # 薄壳
        ├── android-quality-release/  # 薄壳
        ├── android-refactor/         # 薄壳
        ├── android-test-gen/         # 薄壳
        └── android-ui-platform/      # 薄壳
```

## 整体流程

1. 需求输入：让 AI 先整理需求摘要、验收标准、影响模块、风险点和待确认问题。
2. 上下文加载：AI 必须先阅读 `AGENTS.md`、相关 `rules`、`references` 和目标模块代码，再开始设计。
3. 技术设计：AI 输出简短实现计划，列出预计修改文件，并说明模块边界、依赖或业务风险。
4. 开发实现：按小步垂直切片推进，优先完成 `UI State`、`ViewModel`、`Domain/UseCase`、`Data/Repository`、测试。
5. 自查闭环：AI 按 `.ai/checklists/self-review.md` 检查生成代码。
6. 验证执行：根据改动运行单元测试、lint、assemble，涉及设备能力时补充真机或模拟器验证。
7. PR 交付：AI 按 `.ai/checklists/pr-review.md` 生成变更摘要、测试证据、风险和回滚说明。
8. 知识沉淀：当实现改变项目事实时，更新 `module-map.md`、`api-contracts.md` 或 `conventions.md`。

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

模型选择建议：

- 需求拆解、架构审查、复杂 bug：使用推理能力最强的模型。
- 样板代码、测试补齐、文档整理、小型重构：使用更快或成本更低的模型。
- 隐私敏感代码：使用企业版端点、本地模型或已审批的内部模型网关。
- 长任务：要求 AI 先输出计划，再分阶段给出验证结果。

## 接入步骤

推荐把本项目当成“可直接复制的基线模板 + 项目特化叠加层”使用。

1. 复制基线：将以下文件/目录整体复制到目标 Android 仓库根目录（注意它们都是**以点开头的隐藏项**，见下方“复制清单与隐藏目录提醒”）：`AGENTS.md`、`CLAUDE.md`、`GEMINI.md`、`.ai/`（含 `prompts/`、`rules/`、`references/`、`checklists/`）、`.agent/skills/`、`.cursor/`、`.github/`（含 `copilot-instructions.md`），以及 `.workbuddy/skills/`（WorkBuddy 薄壳技能）。
2. 已有配置时合并：如果目标项目已经存在 `project.prompt.md`、`project-rules.md`、`AGENTS.md` 或其他 AI 配置，不要直接覆盖，先对比后把缺失规则增量合并。
3. 保持通用层稳定：`common.prompt.md` 和 `common-rules.md` 只放跨项目通用要求，通常不需要为单个项目修改。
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
| 技能真源 | `.agent/skills/` | 8 个 Android 技能（Claude/Cursor/Codex/Copilot/Gemini 共读） | 多工具技能失效 |
| Cursor 入口 | `.cursor/` | Cursor 项目规则 `.mdc` | Cursor 不自动加载规则 |
| Copilot 入口 | `.github/` | `copilot-instructions.md` | Copilot 不加载规则 |
| WorkBuddy 技能 | `.workbuddy/skills/` | 8 个薄壳技能，跳转 `.agent/skills/` | WorkBuddy 技能不触发 |

**安全复制建议**：

- 用保留隐藏项的命令：`cp -a AIWorkflow/. /path/to/target/` 或 `rsync -a --include='.*' AIWorkflow/ /path/to/target/`。
- 复制后核对：在目标仓库根目录执行 `ls -a`，确认上述以 `.` 开头的目录都在；尤其确认 `.workbuddy/skills/` 下 8 个目录齐全。
- Git：这些隐藏目录默认会被跟踪（除非 `.gitignore` 显式忽略）；复制前检查目标项目的 `.gitignore`，避免误忽略 `.ai/`、`.agent/`、`.workbuddy/`。
- `.agent/skills/` 是技能唯一真源，`.workbuddy/skills/` 仅作薄壳入口；两份不要各自维护，改流程只改 `.agent/skills/` 即可。

### 直接复制后的最小调整

复制到一个新 Android 项目后，最少只需要改这些内容即可开始使用：

- `.ai/prompts/project.prompt.md`：填写项目名、仓库路径、业务背景、主要入口、常用验证命令。
- `.ai/rules/project-rules.md`：填写包名、技术栈、核心模块边界、依赖管理方式、不可违反的项目约束。
- `.ai/references/module-map.md`：根据 `settings.gradle(.kts)` 和模块 `build.gradle(.kts)` 记录模块职责。
- `.ai/references/conventions.md`：记录项目已有命名、资源、测试、日志、异常处理约定。
- `.ai/rules/project-rules.md` 的 `Package Structure Overlay`：填写当前模块化阶段、feature 清单、跨 feature 通信机制和分包校验手段。

对于类似 AndroidToolkit 这类已经存在 `project-rules.md` 的项目，建议把 AIWorkflow 的 `project-rules.md` 当作“检查清单”和“缺口补全来源”，只合并缺少的章节，不覆盖原有真实项目规则。

## 运行规则

- AI 不得凭空创造接口、字段、导航路由、埋点事件、资源名或模块职责。
- AI 必须把否定词作为硬约束处理，例如：不要、禁止、不能、避免、无需、保持不变、not allowed。
- AI 最终输出必须说明：读了什么、改了什么、如何验证、还剩什么风险。
- 团队仍然负责最终 Review。AI 生成代码不能跳过测试、lint、架构审查和隐私检查。
