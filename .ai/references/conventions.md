# Conventions and Anti-Patterns

本文件用于教 AI 项目偏好的 patterns，以及 Review 中反复发现的 mistakes。

## Preferred Patterns

### UI State

```kotlin
data class ExampleUiState(
    val isLoading: Boolean = false,
    val items: List<ItemUiModel> = emptyList(),
    val error: UiError? = null,
)
```

For complex screens, prefer a sealed state when it prevents illegal boolean combinations:

```kotlin
sealed interface ExampleUiState {
    data object Loading : ExampleUiState
    data object Empty : ExampleUiState
    data class Content(val items: List<ItemUiModel>) : ExampleUiState
    data class Error(val error: UiError) : ExampleUiState
}
```

### User Events

```kotlin
sealed interface ExampleUiEvent {
    data object Refresh : ExampleUiEvent
    data class ItemClicked(val id: String) : ExampleUiEvent
}
```

### One-Time Effects

```kotlin
sealed interface ExampleEffect {
    data class NavigateToDetail(val id: String) : ExampleEffect
    data class ShowMessage(val message: String) : ExampleEffect
}
```

## Anti-Patterns

### Calling Network From UI

Bad:

```kotlin
Button(onClick = { api.loadItems() }) { ... }
```

Good:

```kotlin
Button(onClick = { onEvent(ExampleUiEvent.Refresh) }) { ... }
```

### Holding Context in ViewModel

Bad:

```kotlin
class ExampleViewModel(private val context: Context) : ViewModel()
```

Good:

```kotlin
class ExampleViewModel(
    private val getItems: GetItemsUseCase,
) : ViewModel()
```

### Inventing API Fields

Bad:

```kotlin
data class UserDto(val nickname: String, val vipLevel: Int)
```

Good:

只使用 `.ai/references/api-contracts.md`、真实 API interface 或 schema 中存在的字段。

### Leaking Data Models Into UI

Bad:

```kotlin
data class UserDto(val id: String, val nickname: String)
```

Good:

```kotlin
data class UserUiModel(val id: String, val displayName: String)
```

Use explicit mapping when DTO, DB Entity, Domain Model, and UI Model shapes differ.

### Hard-Coded UI Resources

Bad:

```kotlin
Text("Logout", color = Color.Red)
```

Good:

Use project string, color, typography, and design-system tokens.

### Cross-Feature Dependency

Bad:

```kotlin
:feature:profile:impl -> :feature:home:impl
```

Good:

```kotlin
:feature:profile:impl -> :feature:home:api
```

只能依赖对方的 `api` 契约。共享 contract 或 UI 迁移到 `:core:*` 需要归属清晰且存在真实多调用方。

### Package By Layer At Top Level

Bad:

```text
com.example.app/
├── ui/
├── viewmodel/
├── model/
└── repository/
```

Good:

```text
com.example.app/feature/order/{api,ui,domain,data,navigation,di}
```

顶层必须按 feature 切分，层次结构存在于 feature 内部。详见 [`package-structure.md`](package-structure.md)。

### God Package

Bad:

```text
com.example.app/utils/StringUtils.kt, DateUtils.kt, ViewUtils.kt, OrderUtils.kt
```

Good:

就近放在使用方所在层；确需共享时放进 `:core:common` 的具名子包，如 `core/common/result/`、`core/common/dispatcher/`。

### Fake Decoupling Through Core

Bad:

```kotlin
// core/common/OrderStatusHelper.kt
object OrderStatusHelper { fun isRefundable(status: Int): Boolean = ... }
```

`:core:*` 中出现 feature 名即为伪解耦：耦合没有消失，只是换了个位置，而且污染了公共模块。

Good:

```kotlin
// feature/order/api/OrderStatusProvider.kt
interface OrderStatusProvider { fun isRefundable(orderId: String): Boolean }
```

由 `:feature:order:impl` 实现，调用方通过 DI 注入接口。

### Default Public Visibility

Bad:

```kotlin
// feature/order/data/OrderRepositoryImpl.kt
class OrderRepositoryImpl(...) : OrderRepository
```

Good:

```kotlin
// feature/order/data/OrderRepositoryImpl.kt
internal class OrderRepositoryImpl(...) : OrderRepository
```

feature 内默认 `internal`，只有 `api` 层才 `public`。可见性是编译期约束，比文档约定可靠。

### Premature Sinking

Bad:

只有 `feature:order` 一个调用方，就把组件放进 `:core:ui`，之后每个新调用方都往里加参数和分支。

Good:

先留在 feature 内。第二个真实调用方出现时评估，第三个时下沉，并登记到 `module-map.md` 的 Sink Log。

## Documentation Rules

- Review 发现重复 AI mistake 时，新增一个 anti-pattern。
- 示例保持短小。
- 优先使用 project-specific examples，而不是泛泛的 Android 建议。
