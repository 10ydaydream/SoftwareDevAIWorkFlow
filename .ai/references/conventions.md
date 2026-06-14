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
:feature:profile -> :feature:home
```

Good:

Move shared contracts or UI to an approved `:core:*` or `:domain:*` module only after ownership and callers are clear.

## Documentation Rules

- Review 发现重复 AI mistake 时，新增一个 anti-pattern。
- 示例保持短小。
- 优先使用 project-specific examples，而不是泛泛的 Android 建议。
