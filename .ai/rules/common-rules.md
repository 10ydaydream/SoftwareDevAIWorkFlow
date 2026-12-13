# Common Android Rules

这些规则适用于所有接入本工作流的 Android 项目。中文用于表达团队约束，英文保留稳定技术锚点。

本文件只记录跨项目通用规则，不写具体模块名、包名、route、API、埋点或业务约束。项目事实应写入 `project-rules.md` 和 `.ai/references/`。

## Architecture

- UI code 只负责 render state 和 emit events，不承载 business rules。
- ViewModel / Presenter 负责协调 UI State 和 User Events。
- Repository 隐藏 DataSource 细节，不向 UI 或 Domain 泄露实现。
- Domain logic 应该可以脱离 Android framework types 测试。
- DTO、Entity、Domain Model 不一致时必须有显式 mapper。
- Module dependency direction 必须稳定并记录在 `module-map.md`。

## Package Structure

代码组织统一使用 Package By Feature (PBF)。完整规则见 `.ai/project/references/package-structure.md`，本节是必须遵守的硬约束摘要。

- 顶层按 business feature 分包，layer 结构只存在于 feature 内部。禁止在根包直接放 `ui/`、`viewmodel/`、`model/`、`repository/` 这类 layer-first 目录。
- 一个 feature 的 UI、state holder、domain、data、navigation、DI 全部收敛在同一个 feature root 内。feature 内的 `domain/` 和 `data/` 是该 feature 私有的，不等于全局层。
- feature 内类型默认 `internal`，仅本文件使用的用 `private`。只有 feature `api` 层可以是 `public`。
- Feature Public Surface 白名单只有四类：route 常量与导航入口、对外 entry point、对外能力接口、跨 feature 必需的最小 model。`api` 层不得出现 DTO、Entity、Retrofit / Room / SDK 类型。
- Feature 之间禁止直接依赖实现。允许的通信方式只有四种：route 契约、`api` 能力接口 + DI 注入、`:core:*` 共享下沉、应用级事件。
- 多模块下 `:feature:a:impl` 只能依赖 `:feature:b:api`；只有 `:app` 同时可见所有 impl，且只做装配不写业务规则。
- 共享下沉遵循 Rule of Three：1 个调用方不下沉，2 个可选并说明理由，≥3 个或属于平台边界才下沉到 `:core:*`。禁止为"以后可能复用"提前抽象。
- `:core:*` 中不得出现带 feature 名的类型。core 里出现 feature 名视为伪解耦，必须退回 feature `api`。
- 禁止 `utils`、`common`、`helper`、`base`、`misc`、`manager` 作为无职责的通用垃圾桶包名。
- 模块名、包名、目录路径必须一一对应；feature 资源必须带 feature 前缀。
- 新增 public 符号、新增跨 feature 依赖、新增 `:core:*` 文件，任一出现时必须停止并请求确认，并同步登记到 `module-map.md`。

## Kotlin

- Prefer immutable state models。
- 有限状态优先使用 sealed interface / sealed class。
- 避免 unsafe assertion，显式处理 null。
- Coroutine dispatchers 应可注入，方便测试。
- Do not block main thread。

## Jetpack Compose

- State goes down; events go up。
- Composable 尽量保持 side-effect light。
- Side effects 使用 `LaunchedEffect`、`DisposableEffect` 或 lifecycle-aware collection。
- Preview 不依赖真实网络、数据库、登录态或设备服务。
- 必须覆盖 loading、empty、error、success states。

## Android Platform

- Flow、coroutine、observer 使用 lifecycle-aware APIs。
- Deferrable background work 使用 WorkManager。
- 涉及权限时检查 runtime permissions。
- 面向用户的状态流要考虑 configuration changes 和 process death。

## Dependencies

- 优先使用项目已有 libraries、helpers 和 patterns。
- 只有能降低真实复杂度或风险时才新增 dependency。
- 新 dependency 必须说明 purpose、alternatives considered、affected modules。

## Privacy and Security

- Never log credentials、tokens、passwords、precise location、private identifiers 或包含敏感数据的完整 request body。
- 不要把 secrets 写入源码、build scripts、resources、screenshots 或 test fixtures。
- 使用项目认可的 encryption、auth、secure storage helpers。

## Obfuscation / 混淆安全

完整规范见 `.ai/project/references/obfuscation.md`。生成或修改代码时，以下为必须遵守的硬约束（项目开启 R8/ProGuard 时生效）：

- 任何通过反射、序列化（JSON/XML）、Intent/Bundle、AndroidManifest 组件、DI 容器、JNI、WebView JS Bridge 按名称访问的类/方法/字段，必须保证混淆后仍可访问：加 `@Keep` 注解，或在该模块 `proguard-rules.pro` 加 `-keep`。优先 `@Keep`。
- 数据模型（DTO/Entity/SDK/UI Model）用于序列化时，必须使用显式命名注解：`@SerializedName`、`@SerialName`、`@JsonClass(generateAdapter = true)`，不得依赖字段原始名。
- 禁止用类名、方法名、字段名做运行时逻辑：不要 `Class.forName("com.x.Y")` 硬编码，不要 `when(obj::class.simpleName)` 决定行为，不要按字段名反射取值。
- Room 的 `@Entity`、`@Dao`、数据库类，以及 ViewModel、Worker、ContentProvider、自定义 View、Koin 注入类，凡按名实例化者一律 `@Keep`。
- JNI 的 `native` 方法类、WebView `@JavascriptInterface` 方法，必须保留原名（`-keepclasseswithmembernames` / `@Keep`）。
- `shrinkResources true` 时，按名引用的资源用 `res/raw/keep.xml` 或 `tools:keep` 保留。
- 若项目开启混淆，改动涉及上述场景后，必须在 `assembleRelease`/`bundleRelease` 构建下验证，或明确提示用户验证 release 包；关注 `ClassNotFoundException`、`NoSuchMethodException`、`JsonDataException`、`UnsatisfiedLinkError`、资源 `NotFoundException` 等崩溃签名。
- R8 full mode（`android.enableR8.fullMode=true`）下约束更严，凡依赖推断保留的项都要显式 `-keep`。

## Code Generation / 代码生成约束

- 新生成的单个类（或文件）代码行数不得超过 1000 行。
- 若新代码趋于接近或超过 1000 行，**优先通过拆分、设计模式解耦来收敛规模**，并尽量以单一职责原则（SRP）组织整体代码逻辑：一个类只承担一类职责，把不同职责拆到独立类/文件，用委托、策略、组合、接口隔离等方式解耦，而不是堆成一个大类。在生成前就主动规划拆分，而非生成超大文件后再事后拆。
- 仅当确有必要时（如自动生成的契约/协议类、不可拆分的平台胶水代码等）才允许突破 1000 行限制；突破前必须主动停止并询问用户，由用户决策是否允许，AI 不得自行决定跳过该限制。
- 该规则**仅适用于新生成代码**；对已有代码的修改、扩展、追加**不适用**，不要求把既有大文件拆小，也不因现有文件已超 1000 行而触发询问。

## Design Documentation / 设计要点注释

本规则约束 AI 在生成或扩展代码时的「设计表达」质量，与「代码生成约束」互补：后者管规模，本规则管意图是否说清。

- 新增代码（新类、新函数、新模块边界、新跨 feature 契约）必须在关键位置补充**「设计要点」注释**：说明**为什么这样设计**、核心决策与权衡、易误用点、以及必须遵守的约束。注释解释 **intent（意图）**，而不是复述代码在做什么。
- 当场景存在成熟且匹配的设计模式（如策略、工厂、观察者、状态、装饰器、责任链、依赖注入、适配器、模板方法等）时，**优先采用该模式实现**，而不是堆砌过程式代码或巨型函数。选择依据应记在注释里（为何用此模式、替代方案为何不合适）。
- 设计模式只在它**真正降低复杂度或可维护性**时采用；禁止为"展示模式"而引入过度抽象，也禁止在简单场景强行套用。
- 设计决策不平凡（多方案权衡、非显然取舍）时，注释优先写在类型/函数声明上方；涉及跨模块或长期约定的，可在 `.ai/references/` 中补设计记录并链接。
- 该规则适用于**新增代码**；对既有代码的微调不强制补全设计注释，但做结构性改动时应顺手补充关键决策注释。

## Negation Protection

当用户或项目文档出现“不要、禁止、不能、避免、无需、保持不变、not allowed、do not modify”等表达时，把它当作 hard constraint。编辑前先列出 prohibited actions，并检查 plan 是否违反。
