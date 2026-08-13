---
name: android-feature-dev
description: Use when implementing a new Android feature or expanding an existing feature across UI, state holder, domain, data, and tests.
role: dev
---

# Android Feature Development / Android 功能开发

Use this skill when implementing a new Android feature or expanding an existing feature across UI, state holder, domain, data, navigation, and tests.
当任务是在 UI、状态持有者、领域层、数据层、导航和测试中新增或扩展 Android 功能时使用本 skill。

Always follow `AGENTS.md` first.
始终优先遵循 `AGENTS.md`。

## Workflow / 工作流

1. Read `AGENTS.md`, `.ai/rules/`, `.ai/references/package-structure.md`, other relevant `.ai/references/`, target source files, and existing tests. / 阅读 `AGENTS.md`、`.ai/rules/`、`.ai/references/package-structure.md`、其他相关 references、目标源码和既有测试。
2. Confirm target module, ownership, entry points, navigation route, existing components, and test patterns. / 确认目标模块、归属、入口、导航路由、现有组件和测试模式。
3. **Declare the feature root path before writing any code.** All new files must land inside it. / **编码前先声明 feature root 路径**，所有新文件必须落在其中。
4. Restate acceptance criteria and list unknowns. / 复述验收标准并列出未知点。
5. Plan the smallest vertical slice that delivers usable behavior, and list target file paths with layer and visibility. / 规划能交付可用行为的最小垂直切片，并列出目标文件路径、所属层和可见性。
6. Implement only the layers required by the task: UI State, User Events, ViewModel/Presenter, Domain/UseCase, Repository/DataSource, Navigation, Tests. / 只实现任务需要的层：UI State、User Events、ViewModel/Presenter、Domain/UseCase、Repository/DataSource、Navigation、Tests。
7. Run relevant verification commands. / 运行相关验证命令。
8. Update references when project facts changed. / 项目事实变化时更新 references。

## Android Defaults / Android 默认规则

- Prefer Kotlin and existing project patterns. / 优先使用 Kotlin 和项目现有模式。
- Use Unidirectional Data Flow: state down, events up. / 使用单向数据流：状态向下，事件向上。
- Keep business rules out of UI code. / 业务规则不放在 UI 代码中。
- Use lifecycle-aware coroutine and Flow APIs. / 使用生命周期感知的 coroutine 和 Flow API。
- Reuse existing DI, navigation, design system, error mapper, analytics, and dependency management. / 复用现有 DI、导航、设计系统、错误映射、埋点和依赖管理。

## Packaging Defaults / 分包默认规则

Follow Package By Feature. See `.ai/references/package-structure.md`.
遵循 Package By Feature，详见 `.ai/references/package-structure.md`。

- Put every new file inside a single feature root; do not spread one feature across layer-first top-level directories. / 所有新文件放进同一个 feature root，不要把一个功能散布到 layer-first 顶层目录。
- Organize each screen as `ui/{screen}/` containing `Route`, `Screen`, `ViewModel`, `Contract`, and `component/`. / 每个屏幕组织为 `ui/{screen}/`，包含 `Route`、`Screen`、`ViewModel`、`Contract` 和 `component/`。
- Mark every new type `internal` unless it belongs to the feature `api` layer. / 除非属于 feature `api` 层，否则新类型一律 `internal`。
- Keep feature-private models, DTOs, DAOs, and mappers inside the feature; do not put them in `:core:*`. / feature 私有的 model、DTO、DAO、mapper 留在 feature 内，不放进 `:core:*`。
- Do not create shared helpers for a single caller. / 不为单一调用方创建共享 helper。
- Stop and confirm before adding a public symbol, a cross-feature dependency, or a new `:core:*` file. / 新增 public 符号、跨 feature 依赖或 `:core:*` 文件前，先停止并确认。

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
- All new files live inside one feature root, with correct layer and visibility. / 所有新文件位于同一 feature root，层次和可见性正确。
- No new public symbol, cross-feature dependency, or `:core:*` file was added without confirmation. / 未经确认没有新增 public 符号、跨 feature 依赖或 `:core:*` 文件。
- Deleting this feature would still equal deleting one directory plus removing one registration. / 删除该功能仍等于删除一个目录加移除一处注册。
- No invented API fields, routes, analytics events, resources, or module ownership. / 不编造 API 字段、路由、埋点事件、资源或模块归属。
- Behavior changes have tests or documented verification. / 行为变化有测试或明确验证说明。

## Output / 输出

Return change summary, touched modules, verification performed, and residual risks.
最终返回改动摘要、涉及模块、已执行验证和剩余风险。

Also include the packaging impact block. / 同时附上分包影响说明。

```md
Feature root: {path}

New / moved files:
- {path} | layer={api|ui|domain|data|navigation|di} | visibility={public|internal|private}

Cross-feature impact: none | {说明依赖方式与理由}
Public surface change: none | {新增符号 + 理由}
Sink to core: none | {目标模块 + 调用方数量}
module-map.md update: not required | required（{需要更新的行}）
```
