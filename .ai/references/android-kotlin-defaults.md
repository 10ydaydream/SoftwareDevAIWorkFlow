# Android 与 Kotlin 默认规则（详细版）
> Split out from `AGENTS.md` to keep the always-loaded file lean; load on demand.
## Android 与 Kotlin 默认规则

### 项目结构
- 项目已有模块化时优先延续模块化架构。
- 源码按 Package By Feature 组织：`feature/{name}/{api,ui,domain,data,navigation,di}` 加 `core/*`。
- 常见 Android 模块职责包括 `app`、`feature:{name}:api`、`feature:{name}:impl` 和 `core:*`。
- 使用 Gradle Version Catalogs 或项目已有依赖管理方式。
- 除非架构需要且归属清晰，不新增模块。

### Kotlin 规范
- Android 新代码优先使用 Kotlin。
- Java 仅用于遗留代码或互操作需要。
- 优先使用不可变状态模型。
- 有限状态和事件优先使用 `sealed interface` 或 `sealed class`。
- 避免 `!!`，显式处理可空性。
- 仅在提升可读性且不隐藏副作用时使用扩展函数。
- 不阻塞主线程。

### 协程与 Flow
- 优先使用结构化并发和项目认可的 scope。
- 不使用 `GlobalScope`。
- 使用 `StateFlow`、`SharedFlow`、`LiveData` 或项目既有模式暴露 UI 状态。
- 使用 `collectAsStateWithLifecycle`、`repeatOnLifecycle` 等生命周期感知 API 收集 Flow。
- 为可测试性按需注入 dispatcher。
- 明确处理取消和异常。

### UI：Compose 与传统 View
- 项目已使用 Jetpack Compose 时，新 UI 优先使用 Compose。
- 遵循单向数据流：状态向下，事件向上。
- Composable 中尽量减少副作用。
- 有意识地使用 `remember`、`derivedStateOf`、`LaunchedEffect`、`DisposableEffect`。
- 异步数据页面应覆盖 loading、empty、error、success 状态。
- 传统 View 项目中，如果已有 View Binding，优先使用它替代 `findViewById`。
- 除非项目已有且确有收益，不新增 Data Binding。
- 复用现有设计系统组件、主题、尺寸和字符串资源。
### ViewModel 与状态持有者
- ViewModel 或 Presenter 协调 UI 状态、用户事件和用例。
- ViewModel 不持有 `Activity`、`Fragment`、`View` 或 `Composable` 引用。
- 避免在 ViewModel 中直接持有 `Context`；仅在现有模式允许时使用应用级抽象。
- 对导航、snackbar、权限弹窗、外部 intent 等一次性事件使用显式模型。
### 数据、网络与存储
- 使用 Repository 或项目等价抽象访问数据。
- UI 层不直接调用 Retrofit、Room DAO、SDK client 或原始数据源。
- 使用项目认可的 JSON、数据库、缓存和错误处理库。
- 项目支持时，新持久化键值存储优先使用 DataStore。
- 修改数据库 schema 时提供 Room migration。
- 通过现有错误映射器统一网络和数据错误。
- 避免向上层泄露 DTO、Entity、Retrofit、Room 或 SDK 实现细节。
### 依赖注入
- 使用项目已有 DI 方案，例如 Hilt、Dagger、Koin 或手动 DI。
- 未经明确同意，不引入新的 DI 框架。
- 按现有模块习惯使用 qualifier 和 scope。
- 避免循环依赖。
### 导航与平台 API
- 使用项目现有导航系统。
- 将 deep link 视为 API 契约，并更新已有路由登记文档。
- 对相机、位置、媒体、通知、蓝牙等受保护 API 检查运行时权限。
- 可延迟后台任务使用 WorkManager。
- 面向用户的状态需考虑配置变更和进程死亡。

### 性能
- 避免不必要重组、过度绘制、深层布局嵌套和重复昂贵计算。
- 大列表和重媒体页面使用分页或懒加载。
- 避免在 `Application`、Activity 启动或 Composable 组合阶段执行耗时任务。
- 使用现有图片加载和缓存库，不随意新增。
### 无障碍与国际化
- 面向用户的文本放入字符串资源，除非项目使用其他本地化系统。
- 对非装饰性图标和图片添加有意义的 `contentDescription`。
- 按项目标准支持深色主题、字体缩放和屏幕尺寸适配。
- 修改方向敏感布局时考虑 RTL。
### 安全与隐私
- 不记录凭证、令牌、密码、精确位置、私有标识符或敏感请求响应全文。
- 敏感数据使用 Android Keystore 或项目认可的安全存储。
- 签名密钥和 secrets 不进入源码、资源、截图或测试夹具。
- 除非任务明确要求，不修改现有网络安全配置。

