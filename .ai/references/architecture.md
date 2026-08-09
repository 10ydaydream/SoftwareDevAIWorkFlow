# Android Architecture Reference

本文件描述 AI 默认遵循的 Android 架构。若项目采用不同架构，请在这里覆盖，而不是只在聊天里说明。

## Default Architecture

```text
UI -> ViewModel/StateHolder -> Domain/UseCase optional -> Repository -> DataSource/API/DB/SDK
```

默认采用 MVVM + Unidirectional Data Flow + Repository。复杂页面可局部使用 MVI-style State/Event/Effect；复杂业务或中大型项目再引入 Domain/UseCase、Clean Architecture 和模块化。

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

## Architecture Pattern Selection

| Project shape | Preferred pattern |
| --- | --- |
| Demo / small utility | Simplified MVVM |
| Common business app | MVVM + Repository |
| Complex Compose screen | MVVM + MVI-style State/Event/Effect |
| Long-lived medium/large app | MVVM/MVI + Clean Architecture + Modularization |
| Multi-platform shared business | Clean Architecture + KMP Domain/Data |
| Legacy View project | Incremental MVP/MVVM migration toward MVVM |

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
