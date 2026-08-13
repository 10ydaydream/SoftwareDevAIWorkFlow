---
name: android-architecture
description: Use when designing, reviewing, or changing Android app architecture, module boundaries, package/resource conventions, ViewModel/state holder design, MVVM/MVI/Clean Architecture layering, dependency direction, or cross-layer contracts.
role: architecture
---

# Android Architecture / Android 架构

Use this skill when the task touches Android architecture, module boundaries, package/resource conventions, layer responsibilities, dependency direction, public contracts, or cross-feature reuse.
当任务涉及 Android 架构、模块边界、代码分包/资源规范、分层职责、依赖方向、public contract 或跨功能复用时使用本 skill。

This skill generalizes Android architecture guidance from common Cursor rule sets into tool-neutral agent instructions.
本 skill 将常见 Cursor Android 规则中的架构建议转换为通用 AI agent 指令。

Always follow `AGENTS.md` first.
始终优先遵循 `AGENTS.md`。

## Context to Read / 需要阅读的上下文

- `.ai/references/architecture.md` / 架构说明
- `.ai/references/package-structure.md` / 分包规范（PBF）
- `.ai/references/module-map.md` / 模块边界
- `.ai/rules/project-rules.md` / 项目特定规则
- Target module `build.gradle(.kts)` and existing dependencies / 目标模块构建文件和现有依赖
- Nearby source files and tests / 附近源码和测试

## Architecture Defaults / 架构默认规则

- Prefer the architecture already used by the project. / 优先遵循项目现有架构。
- Default to MVVM + Unidirectional Data Flow + Repository; add Domain/UseCase and Clean Architecture only when complexity justifies it. / 默认采用 MVVM + 单向数据流 + Repository；仅在复杂度需要时引入 Domain/UseCase 和 Clean Architecture。
- Common Android layers are UI, ViewModel/StateHolder, optional Domain/UseCase, Repository, DataSource/API/DB/SDK. / 常见 Android 分层为 UI、ViewModel/StateHolder、可选 Domain/UseCase、Repository、DataSource/API/DB/SDK。
- Use MVVM, MVI-style State/Event/Effect, Clean Architecture, or the existing project pattern consistently. / 一致使用 MVVM、MVI 风格 State/Event/Effect、Clean Architecture 或项目既有模式。
- Keep UI code focused on rendering state and emitting events. / UI 代码只负责渲染状态和发出事件。
- Keep business rules in state holders, use cases, domain services, or equivalent project layers. / 业务规则放在状态持有者、用例、领域服务或项目等价层。
- Hide data source details behind repositories or project-approved abstractions. / 通过 Repository 或项目认可抽象隐藏数据源细节。
- Use explicit mappers when DTO, Entity, SDK object, and Domain Model shapes differ. / DTO、Entity、SDK 对象和 Domain Model 结构不同时使用显式 mapper。
- Model loading, empty, error, and content states explicitly. / 显式建模 loading、empty、error、content 状态。
- Treat navigation, snackbars, permission prompts, and external intents as one-time effects. / 将导航、snackbar、权限弹窗和外部 intent 视为一次性 effect。

## Module Rules / 模块规则

- Respect dependency direction documented in `.ai/references/module-map.md`. / 遵循 `.ai/references/module-map.md` 中记录的依赖方向。
- Do not add a new module unless architecture, ownership, and build impact are clear. / 除非架构、归属和构建影响清晰，不新增模块。
- Do not add cross-feature dependencies unless explicitly documented. / 除非明确记录，不新增跨 feature 依赖。
- Move shared code only after at least two real callers exist or a platform boundary requires it. / 只有至少两个真实调用方存在，或平台边界要求时，才移动共享代码。
- Do not expose data-layer implementation types to UI or domain layers. / 不向 UI 或 domain 层暴露数据层实现类型。
- Keep `:core:*` free of feature dependencies. / `:core:*` 不依赖 feature。
- Keep feature modules focused on feature UI, state holders, navigation entry points, and feature-private components. / feature 模块只承载本功能 UI、状态持有者、导航入口和私有组件。

## Package and Resource Rules / 分包与资源规则

Packaging strategy is Package By Feature (PBF). Full rules live in `.ai/references/package-structure.md`; this section is the enforced summary.
分包策略为 Package By Feature (PBF)。完整规则见 `.ai/references/package-structure.md`，本节为必须执行的摘要。

- Split the top level by business feature, and keep layers inside each feature. / 顶层按业务功能切分，层次结构存在于 feature 内部。
- Never create layer-first top-level directories such as `ui/`, `viewmodel/`, `model/`, `repository/` at the root package. / 禁止在根包创建 `ui/`、`viewmodel/`、`model/`、`repository/` 等 layer-first 顶层目录。
- Keep a feature's UI, state holder, domain, data, navigation, and DI inside one feature root. / 一个 feature 的 UI、状态持有者、domain、data、navigation、DI 全部收敛在同一个 feature root。
- Treat a feature's `domain/` and `data/` as feature-private, not as the global layer. / feature 内的 `domain/` 和 `data/` 是该 feature 私有的，不是全局层。
- Organize each screen as a self-contained directory: `Route`, `Screen`, `ViewModel`, `Contract`, `component/`. / 每个屏幕作为自包含目录组织：`Route`、`Screen`、`ViewModel`、`Contract`、`component/`。
- Default every feature type to `internal`; only the feature `api` layer may be `public`. / feature 内类型默认 `internal`，只有 `api` 层可以是 `public`。
- Limit the public surface to routes, entry points, capability interfaces, and minimal cross-feature models. Keep DTO, Entity, Retrofit, Room, and SDK types out of `api`. / Public surface 只允许 route、entry point、能力接口和跨 feature 最小 model；`api` 层不得出现 DTO、Entity、Retrofit、Room、SDK 类型。
- Keep reusable design-system components, theme, icons, typography, spacing, and shared UI tokens in `core:designsystem` / `core:ui` or the project equivalent. / 将复用设计系统组件、主题、图标、字体、间距和共享 UI token 放在 `core:designsystem` / `core:ui` 或项目等价模块。
- Keep feature-private resources and components inside the feature module. / feature 私有资源和组件留在 feature 模块内。
- Avoid hard-coded user-facing strings, colors, dimensions, and route constants. / 避免硬编码用户可见文案、颜色、尺寸和路由常量。
- Prefix every feature's resources with the feature name, such as `home_title` or `profile_avatar_desc`; enforce with `resourcePrefix` when modularized. / 每个 feature 的资源必须带 feature 前缀，如 `home_title`、`profile_avatar_desc`；模块化后用 `resourcePrefix` 强制。
- Avoid junk-drawer package names: `utils`, `common`, `helper`, `base`, `misc`, `manager`. / 避免无职责的垃圾桶包名：`utils`、`common`、`helper`、`base`、`misc`、`manager`。

## Feature Decoupling Rules / 功能解耦规则

- Feature modules must never depend on another feature's implementation. `:feature:a:impl` may only depend on `:feature:b:api`. / feature 之间禁止依赖实现，`:feature:a:impl` 只能依赖 `:feature:b:api`。
- Allow only four cross-feature communication mechanisms: route contract, `api` capability interface with DI, shared sink into `:core:*`, application-level events. / 跨 feature 通信只允许四种：route 契约、`api` 能力接口 + DI、下沉到 `:core:*`、应用级事件。
- Keep `:app` as the only module that sees all implementations; it wires DI and navigation and must not contain business rules. / `:app` 是唯一同时可见所有实现的模块，只做 DI 与导航装配，不写业务规则。
- Never place feature-named types inside `:core:*`. That is fake decoupling and must move back into the feature `api`. / 不得在 `:core:*` 中放带 feature 名的类型，这是伪解耦，必须退回 feature `api`。
- Apply the Rule of Three before sinking shared code: 1 caller stays, 2 callers optional with stated reason, 3+ callers sink and record in `module-map.md`. / 共享下沉遵循 Rule of Three：1 个调用方保留，2 个可选并说明理由，3 个及以上下沉并记录到 `module-map.md`。
- Verify the acceptance criterion: deleting a feature should equal deleting one directory plus removing one registration. / 验收判据：删除一个功能应等于删除一个目录加移除一处注册。

## New File Placement / 新建文件放置

Before creating any file, answer in order. / 新建任何文件前按顺序回答。

1. Which feature root does it belong to? / 它属于哪个 feature root？
2. Which layer inside that feature? `api` / `ui/{screen}` / `domain` / `data` / `navigation` / `di`. / 在 feature 内属于哪一层？
3. What visibility? Default `internal`. / 可见性是什么？默认 `internal`。
4. Does it need cross-feature access? If yes, stop and request confirmation. / 是否需要跨 feature 访问？如果需要，先停止并请求确认。
5. Are there already 2+ real callers justifying a sink into `:core:*`? If not, keep it in the feature. / 是否已有 2 个以上真实调用方支撑下沉？没有就留在 feature 内。

## State Holder Rules / 状态持有者规则

- ViewModel/Presenter coordinates UI state, user events, use cases, and one-time effects. / ViewModel/Presenter 协调 UI 状态、用户事件、用例和一次性效果。
- Expose observable state with the project pattern: `StateFlow`, `LiveData`, or equivalent. / 使用项目模式暴露可观察状态，如 `StateFlow`、`LiveData` 或等价方案。
- Do not hold `Activity`, `Fragment`, `View`, or `Composable` references in ViewModel. / ViewModel 不持有 `Activity`、`Fragment`、`View` 或 `Composable` 引用。
- Avoid raw `Context` in ViewModel unless the project has an approved application-level abstraction. / 避免在 ViewModel 中直接使用 `Context`，除非项目已有认可的应用级抽象。

## Stop Conditions / 停止条件

Stop and ask for confirmation when the change requires any of the following.
当变更需要以下内容时，先停止并请求确认。

- New public API / 新 public API
- New module or cross-module dependency / 新模块或跨模块依赖
- New public symbol in a feature `api` layer / feature `api` 层新增 public 符号
- New cross-feature dependency / 新增跨 feature 依赖
- Sinking code into `:core:*` / 把代码下沉到 `:core:*`
- New package/resource convention that affects the whole project / 影响全项目的新分包或资源规范
- Database schema change / 数据库 schema 变化
- Network/API contract change / 网络或 API 契约变化
- Navigation route or deep link contract change / 导航路由或 deep link 契约变化
- Dependency injection framework change / DI 框架变化
