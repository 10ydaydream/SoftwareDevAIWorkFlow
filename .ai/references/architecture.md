# Android Architecture Reference

本文件描述 AI 默认遵循的 Android 架构。若项目采用不同架构，请在这里覆盖，而不是只在聊天里说明。

## Layers

```text
UI -> ViewModel/Presenter -> Domain/UseCase -> Repository -> DataSource/API/DB/SDK
```

## UI Layer

Responsibilities:

- 渲染 immutable UI State。
- 发出 User Events。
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

Avoid:

- 持有 Activity、Fragment、View 或 Composable 引用。
- 使用难以测试的 hard-coded dispatchers。
- 吞掉错误，不映射为用户可见状态或 telemetry。

## Domain Layer

Responsibilities:

- 承载 business models 和 use cases。
- 在项目采用依赖倒置时定义 Repository interfaces。
- 独立于 Android UI framework APIs。

Avoid:

- API shape 不稳定时直接把 Retrofit DTO 当成 domain model。
- 在 pure business logic 中使用 Android `Context`。

## Data Layer

Responsibilities:

- 实现 repositories。
- 协调 remote、local、cache、SDK data sources。
- 将 DTO、Entity、SDK object 映射为 project models。
- 通过项目认可的 error types 标准化错误。

Avoid:

- 向上泄露 Retrofit、Room、SDK implementation details。
- 将 raw exceptions 直接返回给 UI。

## Cross-Cutting Concerns

- Analytics 必须走 project analytics facade。
- Feature flags 必须走 project feature flag provider。
- Logging 必须避免 private user data。
- Time、randomness、dispatchers、external services 在测试需要时应可注入。

