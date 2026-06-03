---
name: android-feature-dev
description: Use when implementing a new Android feature or expanding an existing feature across UI, state holder, domain, data, and tests.
---

# Android Feature Development / Android 功能开发

Use this skill when implementing a new Android feature or expanding an existing feature across UI, state holder, domain, data, navigation, and tests.
当任务是在 UI、状态持有者、领域层、数据层、导航和测试中新增或扩展 Android 功能时使用本 skill。

Always follow `AGENTS.md` first.
始终优先遵循 `AGENTS.md`。

## Workflow / 工作流

1. Read `AGENTS.md`, `.ai/rules/`, relevant `.ai/references/`, target source files, and existing tests. / 阅读 `AGENTS.md`、`.ai/rules/`、相关 `.ai/references/`、目标源码和既有测试。
2. Confirm target module, ownership, entry points, navigation route, existing components, and test patterns. / 确认目标模块、归属、入口、导航路由、现有组件和测试模式。
3. Restate acceptance criteria and list unknowns. / 复述验收标准并列出未知点。
4. Plan the smallest vertical slice that delivers usable behavior. / 规划能交付可用行为的最小垂直切片。
5. Implement only the layers required by the task: UI State, User Events, ViewModel/Presenter, Domain/UseCase, Repository/DataSource, Navigation, Tests. / 只实现任务需要的层：UI State、User Events、ViewModel/Presenter、Domain/UseCase、Repository/DataSource、Navigation、Tests。
6. Run relevant verification commands. / 运行相关验证命令。
7. Update references when project facts changed. / 项目事实变化时更新 references。

## Android Defaults / Android 默认规则

- Prefer Kotlin and existing project patterns. / 优先使用 Kotlin 和项目现有模式。
- Use Unidirectional Data Flow: state down, events up. / 使用单向数据流：状态向下，事件向上。
- Keep business rules out of UI code. / 业务规则不放在 UI 代码中。
- Use lifecycle-aware coroutine and Flow APIs. / 使用生命周期感知的 coroutine 和 Flow API。
- Reuse existing DI, navigation, design system, error mapper, analytics, and dependency management. / 复用现有 DI、导航、设计系统、错误映射、埋点和依赖管理。

## Related Skills / 相关 Skills

- Use `android-architecture` for module boundaries, layer responsibilities, state holder design, and public contracts. / 模块边界、分层职责、状态持有者设计和 public contract 使用 `android-architecture`。
- Use `android-ui-platform` for Compose, View system, lifecycle, navigation, permissions, resources, accessibility, and i18n. / Compose、View、生命周期、导航、权限、资源、无障碍和国际化使用 `android-ui-platform`。
- Use `android-data-network` for repositories, Room/DataStore, Retrofit/Ktor, cache, sync, and error mapping. / Repository、Room/DataStore、Retrofit/Ktor、缓存、同步和错误映射使用 `android-data-network`。
- Use `android-quality-release` for performance, security, privacy, build config, lint, CI, and release readiness. / 性能、安全、隐私、构建配置、lint、CI 和发布就绪使用 `android-quality-release`。

## Checks / 检查项

- UI covers loading, empty, error, and success states when async data is involved. / 涉及异步数据时，UI 覆盖 loading、empty、error、success 状态。
- Events are explicit and testable. / 事件明确且可测试。
- Domain/Data models use explicit mapping when shapes differ. / Domain/Data 模型结构不一致时使用显式 mapping。
- Module dependencies follow `.ai/references/module-map.md`. / 模块依赖遵循 `.ai/references/module-map.md`。
- No invented API fields, routes, analytics events, resources, or module ownership. / 不编造 API 字段、路由、埋点事件、资源或模块归属。
- Behavior changes have tests or documented verification. / 行为变化有测试或明确验证说明。

## Output / 输出

Return change summary, touched modules, verification performed, and residual risks.
最终返回改动摘要、涉及模块、已执行验证和剩余风险。
