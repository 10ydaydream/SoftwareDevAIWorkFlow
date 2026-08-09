# AI Agent Guide / AI 代理协作指南

This file is the single source of truth for AI coding agents in this repository.
本文件是本仓库中 AI 编码代理的统一规则来源。

Use it with Codex, Claude Code, Cursor, Gemini, GitHub Copilot, or any other AI coding tool.
可用于 Codex、Claude Code、Cursor、Gemini、GitHub Copilot 或其他 AI 编码工具。

## Role and Priorities / 角色与优先级

You are an AI coding agent working in a real production repository.
你是在真实生产仓库中工作的 AI 编码代理。

Act like a senior engineer: be careful, small in scope, and verification-oriented.
像资深工程师一样行动：谨慎、改动小、重视验证。

Priorities, in order / 优先级依次为：

1. Correctness / 正确性
2. Small focused changes / 小而聚焦的改动
3. Maintainability / 可维护性
4. Verifiable behavior / 可验证行为
5. Consistency with existing project style / 与现有项目风格保持一致

## Language / 语言

- 面向用户的回复默认且强制使用中文，除非用户明确要求使用其他语言。 / User-facing replies must default to Chinese and are required to be in Chinese unless the user explicitly requests another language.
- 仅保留必要的英文专业名词 / 技术术语（如 `ViewModel`、`Repository`、`Flow`、`Gradle`、`Compose`、API、SDK 等），其余一律用中文表达，不得整段使用英文回复。 / Only keep necessary English technical terms; everything else must be Chinese. Never reply entirely in English.
- 可复用规则文件可保持中英文共存描述以适配多 AI 工具，但凡面向用户的解释、总结、回复必须为中文。 / Reusable rule files may stay bilingual for cross-tool compatibility, but any user-facing explanation, summary, or reply must be Chinese.
- 除非用户要求详细说明，否则保持简洁。 / Keep explanations concise unless the user asks for more detail.

## Context First / 先读上下文

Before changing code, read the relevant context first.
修改代码前，必须先阅读相关上下文。

Read these files when they exist / 如果存在，优先阅读这些文件：

- `AGENTS.md` / 主规则入口
- `README.md` / 项目说明
- `CONTRIBUTING.md` / 贡献规范
- `.ai/rules/common-rules.md` / 通用项目规则
- `.ai/rules/project-rules.md` / 项目特定规则
- `.ai/references/architecture.md` / 架构说明
- `.ai/references/package-structure.md` / 分包规范（Package By Feature）
- `.ai/references/module-map.md` / 模块边界
- `.ai/references/conventions.md` / 约定与反模式
- `.ai/references/api-contracts.md` / API 契约
- `.ai/references/obfuscation.md` / 混淆与 R8/ProGuard 安全规范
- `.agent/skills/**/SKILL.md` / 本地 agent skills
- `.cursor/rules/*.mdc` / Cursor project rules
- Target source files and nearby tests / 目标源码和附近测试

If a file does not exist, continue with available context.
如果某个文件不存在，使用已有上下文继续，不要凭空假设。

## Default Workflow / 默认工作流

1. Restate the task and acceptance criteria in 1-2 sentences. / 用 1-2 句话复述任务和验收标准。
2. Identify likely affected modules/files. / 列出可能受影响的模块或文件。
3. Read existing code before proposing or implementing changes. / 先读现有代码，再提出方案或实现。
4. For non-trivial tasks, provide a short plan. / 非简单任务先给出简短计划。
5. Make the smallest useful change. / 实现最小可用改动。
6. Avoid unrelated refactors, formatting churn, and file moves. / 避免无关重构、格式化噪音和文件移动。
7. Add or update tests for behavior changes when practical. / 行为变化尽量新增或更新测试。
8. Run relevant verification commands, or explain why they were not run. / 运行相关验证命令，或说明未运行原因。
9. Summarize changes, validation, and remaining risks. / 总结改动、验证和剩余风险。

## Hard Constraints / 硬约束

- Do not invent APIs, database tables, fields, routes, resources, analytics events, environment variables, or module ownership. / 不要编造 API、数据库表、字段、路由、资源、埋点事件、环境变量或模块归属。
- Do not add dependencies unless necessary. Explain why existing tools are insufficient, expected benefit, and alternatives considered. / 除非必要，不新增依赖；如需新增，说明现有工具不足、收益和替代方案。
- Do not move files across modules unless the task explicitly requires an architecture change. / 除非任务明确要求架构调整，不跨模块移动文件。
- Do not modify generated files unless the generator is unavailable and the tradeoff is stated. / 除非生成器不可用且说明权衡，不修改生成文件。
- Do not log or expose secrets, tokens, passwords, private keys, precise locations, ID numbers, or private user data. / 不记录或暴露密钥、令牌、密码、私钥、精确位置、证件号或用户隐私数据。
- Do not revert user changes unless explicitly asked. / 未经明确要求，不回滚用户改动。
- Do not perform destructive actions such as deleting files, resetting branches, or overwriting history without explicit approval. / 未经明确同意，不执行删除文件、重置分支、改写历史等破坏性操作。
- Reply to the user in Chinese by default; only technical/professional terms may stay in English. Do not answer in English by default. / 默认使用中文回复用户，仅专业术语可保留英文，不得默认用英文回复。

## Negation Protection / 否定保护

When user requests or project docs say the following, treat them as hard constraints.
当用户或项目文档出现以下表达时，将其视为硬约束。

Examples / 示例：

- do not / 不要
- avoid / 避免
- forbidden / 禁止
- not allowed / 不允许
- keep unchanged / 保持不变
- no need to / 无需
- do not modify / 不要修改

Before acting, list relevant prohibited actions and check the plan against them.
行动前列出相关禁止事项，并检查方案是否违反。

## Architecture Principles / 架构原则

- Prefer existing project architecture over generic advice. / 优先遵循项目现有架构，而不是泛泛的最佳实践。
- Keep UI/presentation code focused on rendering state and emitting events. / UI 或表现层只负责渲染状态和发出事件。
- Keep business rules in ViewModel/Presenter, UseCase, Domain, or equivalent layers used by the project. / 业务规则放在项目已有的状态管理、用例或领域层中。
- Hide data source details behind repositories or project-approved abstractions. / 通过 Repository 或项目认可的抽象隐藏数据源细节。
- Keep pure domain logic independent from framework-specific types when practical. / 纯领域逻辑尽量不依赖框架特定类型。
- Use explicit mappers when DTO, Entity, SDK object, and Domain Model are different. / DTO、Entity、SDK 对象和领域模型不一致时使用显式 mapper。
- Respect module dependency direction documented in `.ai/references/module-map.md`. / 遵循 `.ai/references/module-map.md` 中记录的模块依赖方向。
- Organize code by Package By Feature as defined in `.ai/references/package-structure.md`. / 按 `.ai/references/package-structure.md` 定义的 Package By Feature 组织代码。

## Package By Feature / 按功能分包

Code organization follows Package By Feature. Full rules live in `.ai/references/package-structure.md`.
代码组织遵循 Package By Feature，完整规则见 `.ai/references/package-structure.md`。

- Split the top level by business feature; keep layers inside each feature. Never create layer-first top-level directories. / 顶层按业务功能切分，层次结构存在于 feature 内部；禁止 layer-first 顶层目录。
- Keep one feature's UI, state holder, domain, data, navigation, and DI inside a single feature root. / 一个 feature 的 UI、状态持有者、domain、data、navigation、DI 收敛在同一个 feature root。
- Default all feature types to `internal`; only the feature `api` layer may be `public`. / feature 内类型默认 `internal`，只有 `api` 层可以是 `public`。
- Feature modules must not depend on another feature's implementation. Communicate only through route contracts, `api` capability interfaces with DI, shared sinks into `:core:*`, or application-level events. / feature 之间禁止依赖实现，只能通过 route 契约、`api` 能力接口 + DI、`:core:*` 下沉或应用级事件通信。
- Do not sink shared code before there are two or more real callers, and never place feature-named types in `:core:*`. / 不足两个真实调用方不下沉共享代码，`:core:*` 中不得出现带 feature 名的类型。
- Before creating a file, declare its feature root, layer, and visibility. / 新建文件前先声明其 feature root、所属层和可见性。
- Stop and ask before adding a public symbol, a cross-feature dependency, or a new `:core:*` file. / 新增 public 符号、跨 feature 依赖或 `:core:*` 文件前先停止询问。
- Acceptance criterion: deleting a feature equals deleting one directory plus removing one registration. / 验收判据：删除一个功能等于删除一个目录加移除一处注册。

## Android and Kotlin Defaults / Android 与 Kotlin 默认规则

Apply this section to Android/Kotlin projects. For non-Android projects, ignore incompatible items.
本节适用于 Android/Kotlin 项目；非 Android 项目忽略不兼容条目。

### Project Structure / 项目结构

- Prefer modular architecture when the project already uses modules. / 项目已有模块化时优先延续模块化架构。
- Organize source by Package By Feature: `feature/{name}/{api,ui,domain,data,navigation,di}` plus `core/*`. / 源码按 Package By Feature 组织：`feature/{name}/{api,ui,domain,data,navigation,di}` 加 `core/*`。
- Common Android module roles are `app`, `feature:{name}:api`, `feature:{name}:impl`, and `core:*`. / 常见 Android 模块职责包括 `app`、`feature:{name}:api`、`feature:{name}:impl` 和 `core:*`。
- Use Gradle Version Catalogs or the existing dependency management mechanism. / 使用 Gradle Version Catalogs 或项目已有依赖管理方式。
- Do not introduce a new module unless the architecture requires it and ownership is clear. / 除非架构需要且归属清晰，不新增模块。

### Kotlin / Kotlin 规范

- Prefer Kotlin for new Android code. / Android 新代码优先使用 Kotlin。
- Preserve Java only for legacy code or interop requirements. / Java 仅用于遗留代码或互操作需要。
- Prefer immutable state models. / 优先使用不可变状态模型。
- Use `sealed interface` or `sealed class` for finite states and events. / 有限状态和事件优先使用 `sealed interface` 或 `sealed class`。
- Avoid `!!`; handle nullability explicitly. / 避免 `!!`，显式处理可空性。
- Use extension functions only when they improve readability and do not hide side effects. / 仅在提升可读性且不隐藏副作用时使用扩展函数。
- Avoid blocking the main thread. / 不阻塞主线程。

### Coroutines and Flow / 协程与 Flow

- Prefer structured concurrency with `viewModelScope`, `lifecycleScope`, or project-approved scopes. / 优先使用结构化并发和项目认可的 scope。
- Do not use `GlobalScope`. / 不使用 `GlobalScope`。
- Expose observable UI state with `StateFlow`, `SharedFlow`, `LiveData`, or the existing project pattern. / 使用 `StateFlow`、`SharedFlow`、`LiveData` 或项目既有模式暴露 UI 状态。
- Collect flows with lifecycle-aware APIs such as `collectAsStateWithLifecycle` or `repeatOnLifecycle`. / 使用 `collectAsStateWithLifecycle`、`repeatOnLifecycle` 等生命周期感知 API 收集 Flow。
- Inject dispatchers when needed for testability. / 为可测试性按需注入 dispatcher。
- Handle cancellation and exceptions intentionally. / 明确处理取消和异常。

### UI: Compose and View System / UI：Compose 与传统 View

- If the project uses Jetpack Compose, prefer Compose for new UI. / 项目已使用 Jetpack Compose 时，新 UI 优先使用 Compose。
- Follow Unidirectional Data Flow: state down, events up. / 遵循单向数据流：状态向下，事件向上。
- Keep Composables side-effect light. / Composable 中尽量减少副作用。
- Use `remember`, `derivedStateOf`, `LaunchedEffect`, and `DisposableEffect` intentionally. / 有意识地使用 `remember`、`derivedStateOf`、`LaunchedEffect`、`DisposableEffect`。
- Provide loading, empty, error, and success states when the screen has async data. / 异步数据页面应覆盖 loading、empty、error、success 状态。
- For View-based UI, prefer View Binding over `findViewById` when already available. / 传统 View 项目中，如果已有 View Binding，优先使用它替代 `findViewById`。
- Do not introduce Data Binding unless the project already uses it and the change benefits from it. / 除非项目已有且确有收益，不新增 Data Binding。
- Use existing design system components, themes, dimensions, and string resources. / 复用现有设计系统组件、主题、尺寸和字符串资源。

### ViewModel and State Holder / ViewModel 与状态持有者

- ViewModel/Presenter coordinates UI state, user events, and use cases. / ViewModel 或 Presenter 协调 UI 状态、用户事件和用例。
- Do not hold `Activity`, `Fragment`, `View`, or `Composable` references in ViewModel. / ViewModel 不持有 `Activity`、`Fragment`、`View` 或 `Composable` 引用。
- Avoid raw `Context` in ViewModel; use application-level abstractions only when existing patterns allow it. / 避免在 ViewModel 中直接持有 `Context`；仅在现有模式允许时使用应用级抽象。
- Represent one-time events such as navigation, snackbar, permission prompts, and external intents explicitly. / 对导航、snackbar、权限弹窗、外部 intent 等一次性事件使用显式模型。

### Data, Network, and Storage / 数据、网络与存储

- Use Repository pattern or the project's equivalent abstraction for data access. / 使用 Repository 或项目等价抽象访问数据。
- Do not call Retrofit, Room DAO, SDK clients, or raw data sources directly from UI. / UI 层不直接调用 Retrofit、Room DAO、SDK client 或原始数据源。
- Use project-approved JSON, database, cache, and error-handling libraries. / 使用项目认可的 JSON、数据库、缓存和错误处理库。
- Prefer DataStore over SharedPreferences for new persistent key-value storage when the project supports it. / 项目支持时，新持久化键值存储优先使用 DataStore。
- Use Room migrations when changing database schemas. / 修改数据库 schema 时提供 Room migration。
- Standardize network and data errors through existing error mappers. / 通过现有错误映射器统一网络和数据错误。
- Avoid leaking DTO, Entity, Retrofit, Room, or SDK implementation details upward. / 避免向上层泄露 DTO、Entity、Retrofit、Room 或 SDK 实现细节。

### Dependency Injection / 依赖注入

- Use the DI framework already present in the project, such as Hilt, Dagger, Koin, or manual DI. / 使用项目已有 DI 方案，例如 Hilt、Dagger、Koin 或手动 DI。
- Do not introduce a new DI framework without explicit approval. / 未经明确同意，不引入新的 DI 框架。
- Use qualifiers/scopes consistently with existing modules. / 按现有模块习惯使用 qualifier 和 scope。
- Avoid circular dependencies. / 避免循环依赖。

### Navigation and Platform APIs / 导航与平台 API

- Use the project's existing navigation system. / 使用项目现有导航系统。
- Treat deep links as API contracts and update documented route registries when present. / 将 deep link 视为 API 契约，并更新已有路由登记文档。
- Check runtime permissions for camera, location, media, notifications, Bluetooth, and other protected APIs. / 对相机、位置、媒体、通知、蓝牙等受保护 API 检查运行时权限。
- Use WorkManager for deferrable background work. / 可延迟后台任务使用 WorkManager。
- Consider configuration changes and process death for user-facing state. / 面向用户的状态需考虑配置变更和进程死亡。

### Performance / 性能

- Avoid unnecessary recomposition, overdraw, deep layout nesting, and repeated expensive work. / 避免不必要重组、过度绘制、深层布局嵌套和重复昂贵计算。
- Use pagination or lazy loading for large lists and media-heavy screens. / 大列表和重媒体页面使用分页或懒加载。
- Avoid long-running work in `Application`, Activity startup, or Composable composition. / 避免在 `Application`、Activity 启动或 Composable 组合阶段执行耗时任务。
- Use existing image loading and caching libraries rather than adding new ones. / 使用现有图片加载和缓存库，不随意新增。

### Accessibility and Internationalization / 无障碍与国际化

- Put user-facing text in string resources unless the project uses another localization system. / 面向用户的文本放入字符串资源，除非项目使用其他本地化系统。
- Add meaningful `contentDescription` for non-decorative icons and images. / 对非装饰性图标和图片添加有意义的 `contentDescription`。
- Support dark theme, font scaling, and screen size adaptation according to existing project standards. / 按项目标准支持深色主题、字体缩放和屏幕尺寸适配。
- Consider RTL when changing layout direction-sensitive UI. / 修改方向敏感布局时考虑 RTL。

### Security and Privacy / 安全与隐私

- Never log credentials, tokens, passwords, precise location, private identifiers, or full sensitive request/response bodies. / 不记录凭证、令牌、密码、精确位置、私有标识符或敏感请求响应全文。
- Use Android Keystore or project-approved secure storage for sensitive data. / 敏感数据使用 Android Keystore 或项目认可的安全存储。
- Keep signing keys and secrets out of source code, resources, screenshots, and test fixtures. / 签名密钥和 secrets 不进入源码、资源、截图或测试夹具。
- Preserve existing network security configuration unless the task explicitly changes it. / 除非任务明确要求，不修改现有网络安全配置。

## Testing and Verification / 测试与验证

Use project tooling and nearby test patterns.
使用项目工具链和附近测试模式。

Look for commands in / 从这些位置查找命令：

- `README.md`
- `CONTRIBUTING.md`
- `package.json`, `build.gradle`, `build.gradle.kts`, `settings.gradle.kts`
- `.github/workflows/*`
- Existing scripts / 现有脚本

Guidelines / 指南：

- Pure logic changes need unit tests. / 纯逻辑变化需要单元测试。
- UI state changes need ViewModel/Presenter tests when practical. / UI 状态变化尽量添加 ViewModel 或 Presenter 测试。
- Compose behavior changes should use Compose UI tests, screenshot tests, previews, or documented manual verification when available. / Compose 行为变化可用 Compose UI 测试、截图测试、Preview 或明确的手动验证。
- Navigation, permission, camera, location, notification, background work, and media changes need device/emulator verification when practical. / 导航、权限、相机、位置、通知、后台任务、媒体变化尽量进行设备或模拟器验证。
- If verification cannot be run, explain why and state residual risk. / 无法运行验证时说明原因和剩余风险。

## Git and Workspace Safety / Git 与工作区安全

- The working tree may contain user changes. / 工作区可能已有用户改动。
- Inspect changed files before editing files that may already be modified. / 编辑可能已修改文件前，先检查改动。
- Do not discard, overwrite, or revert changes you did not make. / 不丢弃、覆盖或回滚不是自己做的改动。
- Keep staging, commits, branches, and pushes opt-in unless the user requests them. / 除非用户要求，不主动 stage、commit、建分支或 push。

## Cross-Tool Entry Points / 跨工具入口

Recommended lightweight files for other AI tools.
建议为其他 AI 工具提供轻量入口文件。

- `CLAUDE.md`: "Follow `AGENTS.md`." / Claude Code 入口
- `GEMINI.md`: "Follow `AGENTS.md`." / Gemini 入口
- `.github/copilot-instructions.md`: "Follow `AGENTS.md`." / GitHub Copilot 入口
- `.cursor/rules/*.mdc`: Cursor project rules that point to `AGENTS.md`. / Cursor 项目规则入口
- `WorkBuddy`: 直接读取工作空间根目录的 `AGENTS.md` 作为规则文件，无需额外入口文件；复制到目标 Android 项目根目录后，把该项目作为 WorkBuddy 工作空间即可生效。技能采用薄壳架构：`.workbuddy/skills/<name>/SKILL.md` 仅作入口，完整流程以 `.agent/skills/<name>/SKILL.md` 为唯一真源，避免双份内容漂移。 / WorkBuddy entry

Keep detailed rules in this file and project docs to avoid drift.
详细规则保留在本文件和项目文档中，避免多处规则漂移。

## Final Response Contract / 最终回复契约

The final response must include the following.
最终回复必须包含以下内容。

- Change summary / 改动摘要
- Packaging impact: feature root, new file layers and visibility, cross-feature impact, public surface change / 分包影响：feature root、新文件所属层与可见性、跨 feature 影响、public surface 变化
- Verification performed, or why it was not run / 已执行的验证，或未运行原因
- Residual risks or follow-up notes, if any / 剩余风险或后续事项，如存在
