# Project Rules - Copy-Ready Android Overlay

本文件是项目特有规则层，可随 `.ai/` 直接复制到 Android 仓库。复制后先保持可用，再逐步特化；不要为了填满模板而编造项目事实。

If this file is copied into an existing project that already has project rules, merge incrementally. Do not overwrite existing project-specific rules without review.

## Project Facts

复制到真实项目后，优先维护本节。未知项保留 `TBD`，由 AI 在任务开始前读取仓库确认。

- Project name: `TBD`
- Main package namespace: `TBD`
- Product type: `TBD`
- Min SDK / Target SDK: `TBD`
- UI stack: `TBD`
- Architecture style: `TBD`
- Dependency injection: `TBD`
- Network stack: `TBD`
- Database / storage: `TBD`
- Image loading: `TBD`
- Analytics / logging facade: `TBD`
- Design system package or module: `TBD`
- Feature flag provider: `TBD`
- Verification commands:
  - Unit tests: `TBD`
  - Android tests: `TBD`
  - Lint: `TBD`
  - Assemble: `TBD`

## Baseline Module Boundary Policy

如果项目尚未维护完整模块表，AI 必须先读取 `settings.gradle(.kts)`、各模块 `build.gradle(.kts)` 和现有依赖关系，再提出模块归属判断。

通用默认规则：

- `:app` or application module: app assembly, DI wiring, top-level navigation, process-level configuration.
- `feature` modules: feature UI, feature state holders, feature-specific navigation, feature-specific presentation logic.
- `core` / `common` modules: reusable platform, UI, data, domain, testing, or utility capabilities.
- `data` layer: repository implementations, data source composition, DTO / Entity mapping.
- `domain` layer: domain models, repository interfaces, use cases, business rules.
- `ui` / design system layer: reusable visual components, theme, tokens, UI utilities.

Hard rules:

- Feature modules must not depend on sibling feature modules unless explicitly documented in `.ai/references/module-map.md`.
- UI code must not directly call Retrofit, Room DAO, SDK clients, raw data sources, or blocking I/O.
- Domain code must not depend on Android UI framework types.
- Shared abstractions move into `core` only when there are real multiple callers or a clear platform boundary.
- New module dependencies must preserve the existing dependency direction.

## Naming Defaults

如果项目已有命名规范，以项目现状为准；否则使用以下默认规则：

- UI state: `{ScreenName}UiState`
- User event: `{ScreenName}UiEvent`
- One-time effect: `{ScreenName}Effect`
- ViewModel: `{ScreenName}ViewModel`
- Use case: `{Verb}{Noun}UseCase`
- Repository interface: `{Noun}Repository`
- Repository implementation: `{Noun}RepositoryImpl`
- Mapper: `{Source}To{Target}Mapper` or local extension mapping function, following existing style.

## Resource Policy

- Resource names must follow existing prefix and naming conventions.
- Do not create duplicate strings, colors, dimensions, drawables, or icons when an equivalent resource already exists.
- User-facing text should live in `strings.xml` unless the project explicitly uses another localization strategy.
- Compose previews, screenshots, and sample data must not depend on real network, login state, private account data, or device-only services.

## Dependency Policy

- New third-party dependencies require explicit confirmation or a documented project rule.
- Dependency versions must be changed through the existing dependency mechanism, such as `libs.versions.toml`, buildSrc, convention plugins, or root Gradle config.
- Prefer existing libraries, helpers, wrappers, and platform APIs before adding a dependency.
- When proposing a dependency, record purpose, affected modules, alternatives considered, and verification impact.

## Verification Policy

默认验证优先级：

1. Pure logic changes: unit tests.
2. UI state changes: ViewModel / Presenter tests.
3. Compose behavior changes: Compose UI tests, screenshot tests, previews, or manual UI verification according to project support.
4. Navigation, permission, camera, location, notification, background work, storage, or SDK integration: device/emulator verification.
5. Build script or dependency changes: Gradle sync equivalent, affected module assemble, and relevant tests.

如果命令仍是 `TBD`，AI 必须先从 Gradle tasks、README、CI workflow 或 existing scripts 中推断可运行命令，并在最终结果说明依据。

## Project-Specific Hard Constraints

把真实项目中绝对不能违反的规则写在这里。示例项复制后需要替换或删除：

- Login route: `TBD`
- Error mapper: `TBD`
- Analytics facade: `TBD`
- Deep link registry: `TBD`
- Global coroutine dispatcher provider: `TBD`
- Do not modify: `TBD`

