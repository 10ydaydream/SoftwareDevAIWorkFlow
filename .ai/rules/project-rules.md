# Project Rules Template

把占位符替换为真实项目事实。本文件应短、硬、及时更新。

## Module Boundaries

- `:app`: app assembly、DI wiring、top-level navigation。
- `:libs:{name}`: the capability for independent reuse supports the module。
- `:core:ui`: reusable design system components only。
- `:core:network`: network client、interceptors、serialization、shared network error types。
- `:core:data`: repository implementations 和 data source composition。
- `:core:domain`: domain models、repository interfaces、use cases。
- `:feature:{name}`: feature UI、feature ViewModels、feature-specific state and navigation。

Rules:

- Feature modules 不得直接依赖其他 feature modules，除非本文件明确记录。
- UI modules 不得直接调用 Retrofit、Room DAO、SDK clients 或 raw data sources。
- Domain modules 不得依赖 Android UI framework types。
- Shared code 只有在至少两个真实调用方存在，或平台边界要求时，才移动到 `core`。

## Naming

- UI state: `{ScreenName}UiState`
- User event: `{ScreenName}UiEvent`
- One-time effect: `{ScreenName}Effect`
- ViewModel: `{ScreenName}ViewModel`
- Use case: `{Verb}{Noun}UseCase`
- Repository interface: `{Noun}Repository`
- Repository implementation: `{Noun}RepositoryImpl`

## Business Constraints

- Login route: `{login_route}`
- Error mapper: `{error_mapper}`
- Analytics facade: `{analytics_facade}`
- Design system package: `{design_system_package}`
- Deep link registry: `{deep_link_registry}`
- Feature flag provider: `{feature_flag_provider}`

## Dependency Policy

- 新 third-party dependencies 需要团队确认。
- Dependency versions 必须通过 version catalog 或项目既有依赖管理机制变更。
- 如果标准库或项目已有 helper 能解决，不新增 dependency。

## Verification Policy

- Pure logic changes 需要 unit tests。
- UI state changes 需要 ViewModel / Presenter tests。
- Compose behavior changes 在项目支持时需要 screenshot、preview 或 Compose UI tests。
- Navigation、permission、camera、location、notification、background work 变化需要 device/emulator verification。

