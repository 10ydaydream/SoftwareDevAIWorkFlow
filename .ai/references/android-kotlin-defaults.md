# Android 与 Kotlin 默认规则（详细版） / Android & Kotlin Defaults (full)

> 本文件由 `AGENTS.md` 拆分而出，仅在需要时加载；`AGENTS.md` 只保留强制要点。
> Split out from `AGENTS.md` to keep the always-loaded file lean; load on demand.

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

