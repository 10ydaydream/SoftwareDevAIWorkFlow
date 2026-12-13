# Android Architecture Reference

本文件描述 AI 默认遵循的 Android 架构。若项目采用不同架构，请在这里覆盖，而不是只在聊天里说明。

## Default Architecture

```text
UI -> ViewModel/Store -> Domain/UseCase optional -> Repository -> DataSource/API/DB/SDK
```

默认采用 **MVI 首选 / MVVM 兜底** 的单向数据流架构（UDF + Repository）。新项目、中大型项目、复杂交互页默认使用 MVI（Intent/Processor/Reducer/Effect）；已固化为 MVVM 或使用 View 体系的存量项目沿用 MVVM + UDF。具体选型由「Architecture Auto-Detection」按项目事实决定，结果写入 `.ai/project/rules/project-rules.md` 的 `Architecture style` 字段。

两种范式都要求**极致单一职责**：每个类只有一个变更理由。MVI 用 `Intent`（意图）、`Processor`/`Reducer`（纯函数状态变换）、`Effect`（一次性副作用）围成的契约承载；MVVM 用 `StateFlow`/`LiveData` 暴露状态、`onEvent`/`UiEvent` 接收事件。

## UI Layer

Responsibilities:

- 渲染 immutable UI State。
- 发出 User Events。
- 收集 observable state，并将事件上抛给 state holder。
- 展示 loading、empty、error、success states。
- 将 business rules 委托给 state holder 或 domain logic。

Avoid:

- 直接调用 network、database 或 vendor SDK。
- 在 Composable、Fragment、Activity 中写复杂业务规则。
- 把 long-running work 错误绑定到 view lifecycle。

## State Holder

通常是 ViewModel / Presenter / Controller。

Responsibilities:

- 将 User Events 转换为 state transitions。
- 协调 UseCase 和 Repository。
- 暴露 observable UI State。
- 通过 one-time effects 表示 navigation、snackbar、permission prompt、external intent。
- 对复杂页面使用明确的 State/Event/Effect contract。

Avoid:

- 持有 Activity、Fragment、View 或 Composable 引用。
- 使用难以测试的 hard-coded dispatchers。
- 吞掉错误，不映射为用户可见状态或 telemetry。
- 将 Retrofit、Room DAO、vendor SDK 直接暴露给 UI。

## Domain Layer

Responsibilities:

- 承载 business models 和 use cases。
- 在项目采用依赖倒置时定义 Repository interfaces。
- 独立于 Android UI framework APIs。
- 放置可复用业务规则，而不是简单转调。

Avoid:

- API shape 不稳定时直接把 Retrofit DTO 当成 domain model。
- 在 pure business logic 中使用 Android `Context`。
- 为简单 CRUD 页面强行创建空壳 UseCase。

## Data Layer

Responsibilities:

- 实现 repositories。
- 协调 remote、local、cache、SDK data sources。
- 将 DTO、Entity、SDK object 映射为 project models。
- 通过项目认可的 error types 标准化错误。

Avoid:

- 向上泄露 Retrofit、Room、SDK implementation details。
- 将 raw exceptions 直接返回给 UI。
- DTO、DB Entity、Domain Model 混用。

## Architecture Auto-Detection

AI 不靠猜，而是按以下优先级确定本项目（或当前 feature）采用 MVI 还是 MVVM：

1. **显式声明优先**：若 `.ai/project/rules/project-rules.md` 的 `Architecture style` 已为 `detected:MVI` / `detected:MVVM` / 显式 `MVVM` / `MVI`，直接采用，不再扫描。
2. **源码信号扫描**：否则运行 `.ai/scripts/detect_arch.py`，扫描约定目录（默认 `app/src`、`feature/`、`**/ui/`、`src/main/kotlin`、`src/main/java` 等）识别信号：
   - **MVI 信号**：`sealed interface ...Intent` / `...Effect`、`reduce(`、`MviViewModel` / `MviStore` / `Store<`、Orbit / MVIKotlin / Uniflow / Freeletics-Reduce 等库 import。
   - **MVVM 信号**：`StateFlow` / `LiveData` + `onEvent` / `handleEvent`、典型 `UiState` + `UiEvent` 但无 `reduce`、ViewModel 直接持有 `Job`/协程发起网络。
3. **绿地默认 MVI**：未声明且扫描 ambiguous 时，默认 `MVI`，并在 `project-rules.md` 记录 `Architecture style = detected:MVI` 与命中理由。
4. **落档**：检测结果写入 `.ai/project/rules/project-rules.md` 的 `Architecture style` 字段，后续会话直接读取，避免重复扫描与漂移。

> **切换需确认（stop condition）**：一旦 `Architecture style` 已落档，AI 不得在未与用户确认的情况下切换范式。若发现项目事实与落档值冲突，先停止并说明，请用户确认是否更新落档值。

## MVI Contract Skeleton

MVI 用四个 `sealed interface`/纯函数类把「意图、变换、副作用」彻底解耦，天然承载极致单一职责：

```kotlin
// Intent：用户/系统意图，唯一触发状态变化的入口
sealed interface OrderListIntent {
    data object Refresh : OrderListIntent
    data class ItemClicked(val id: String) : OrderListIntent
}

// State：不可变全量 UI 状态（sealed 防止非法布尔组合）
data class OrderListState(
    val isLoading: Boolean = false,
    val items: List<OrderItemUiModel> = emptyList(),
    val error: UiError? = null,
)

// Effect：一次性副作用（导航、snackbar、权限）
sealed interface OrderListEffect {
    data class NavigateToDetail(val id: String) : OrderListEffect
    data class ShowMessage(val message: String) : OrderListEffect
}

// Processor/Reducer：纯函数，把 (State, Intent) -> (State, List<Effect>)
// 业务编排放此处，ViewModel/Store 只负责装配与生命周期
class OrderListProcessor {
    fun reduce(state: OrderListState, intent: OrderListIntent): Pair<OrderListState, List<OrderListEffect>> =
        when (intent) {
            OrderListIntent.Refresh -> state.copy(isLoading = true) to emptyList()
            is OrderListIntent.ItemClicked -> state to listOf(OrderListEffect.NavigateToDetail(intent.id))
        }
}
```

极致单一职责边界：

- `Intent` 只描述「发生了什么」，不含逻辑。
- `Processor`/`Reducer` 是**纯函数**：同输入同输出、无副作用、可单测。
- `Effect` 只承载**一次性**副作用；所有 long-running work（网络、DB、SDK）在 Processor 内以不可变结果返回新 State。
- `ViewModel`/`Store` 只做装配：持有 State、派发 Intent、收集 Effect，不含业务分支。
- 超过复杂度阈值（如单屏 >3 个并发数据源、复杂状态机）时，MVVM 就地升级为 MVI，不改模块结构。

## Architecture Pattern Selection

| Project shape | Preferred pattern |
| --- | --- |
| Demo / small utility | Simplified MVVM |
| Common business app（已固化 MVVM） | MVVM + Repository |
| **绿地 / 中大型 / 复杂交互页** | **MVI（Intent/Processor/Reducer/Effect）+ Repository（默认）** |
| Complex Compose screen | MVI（Intent/Processor/Reducer/Effect）或 MVVM + MVI-style State/Event/Effect |
| Long-lived medium/large app | MVI + Clean Architecture + Modularization |
| Multi-platform shared business | Clean Architecture + KMP Domain/Data |
| Legacy View project | Incremental MVP/MVVM migration toward MVVM/MVI |

## Package Defaults

分包策略统一采用 **Package By Feature (PBF)**：顶层按业务功能切分，功能内部再分层。完整规则、可见性策略、跨 feature 通信机制、下沉判定和演进路径见 [`package-structure.md`](package-structure.md)，本节只保留骨架摘要。

Single-module projects:

```text
feature/{name}/{api,ui,domain,data,navigation,di}
core/{designsystem,ui,domain,data,network,database,common,testing}
navigation
di
```

Multi-module projects:

```text
:app
:feature:{name}:api
:feature:{name}:impl
:core:designsystem
:core:ui
:core:domain
:core:data
:core:network
:core:database
:core:common
:core:testing
```

Compose feature modules should usually organize each screen as a self-contained directory:

```text
ui/{screen}/
├── {Screen}Route.kt
├── {Screen}Screen.kt
├── {Screen}ViewModel.kt
├── {Screen}Contract.kt
└── component/
```

`Route` wires navigation, DI, and state collection; `Screen` stays as pure UI rendering.

Hard constraints:

- 禁止顶层按层分包（PBL），即 `ui/`、`viewmodel/`、`model/`、`repository/` 直接位于根包。
- feature 内类型默认 `internal`，只有 `api` 层可以是 `public`。
- `:feature:a:impl` 只能依赖 `:feature:b:api`，不得依赖 `:feature:b:impl`。
- 只有 `:app` 同时可见所有 impl，负责 DI 绑定与导航组装。
- 一个 feature 的 `domain/` 和 `data/` 是该 feature 私有的，不等于全局领域层。

## Resource Defaults

- Put global design system tokens and reusable components in `core:ui` or equivalent.
- Keep feature-private resources inside the feature module.
- Use semantic colors, spacing, typography, and shapes; avoid hard-coded UI constants.
- Every feature must use a resource prefix matching its feature name, such as `home_title`; multi-module projects should enforce it with `resourcePrefix` in the module build script.
- Put user-facing text in string resources unless project Compose conventions explicitly centralize strings elsewhere.
- Keep debug-only Manifest and resources in debug source sets.

## Cross-Cutting Concerns

- Analytics 必须走 project analytics facade。
- Feature flags 必须走 project feature flag provider。
- Logging 必须避免 private user data。
- Time、randomness、dispatchers、external services 在测试需要时应可注入。
