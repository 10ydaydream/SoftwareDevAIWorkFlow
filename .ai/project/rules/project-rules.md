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
- Architecture style: `auto-detected (MVVM|MVI)`；首次任务前由 `.ai/scripts/detect_arch.py` 或读取仓库确认，落档为 `detected:MVVM` / `detected:MVI`，后续会话直接读取（绿地默认 MVI）。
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

- Feature modules must not depend on sibling feature modules unless explicitly documented in `.ai/project/references/module-map.md`.
- UI code must not directly call Retrofit, Room DAO, SDK clients, raw data sources, or blocking I/O.
- Domain code must not depend on Android UI framework types.
- Shared abstractions move into `core` only when there are real multiple callers or a clear platform boundary.
- New module dependencies must preserve the existing dependency direction.

## Architecture Style (MVI / MVVM)

本项目采用「模块化（维持）+ MVI 首选 / MVVM 兜底 + 极致单一职责」的架构目标。`Architecture style` 字段记录当前已落档的范式，AI 据此选择 MVI 或 MVVM 契约生成代码。

检测与落档约定：

- **显式声明优先**：若 `Architecture style` 已是 `detected:MVI` / `detected:MVVM` / 显式 `MVVM` / `MVI`，直接采用，不再扫描。
- **源码信号扫描**：否则运行 `.ai/scripts/detect_arch.py` 识别 MVI 信号（`sealed ...Intent`/`...Effect`、`reduce(`、`Mvi*`/`Store<`、Orbit/MVIKotlin 等）或 MVVM 信号（`StateFlow`/`LiveData` + `onEvent`）。
- **绿地默认 MVI**：未声明且 ambiguous 时默认 `MVI`，并落档 `Architecture style = detected:MVI` 与命中理由。
- **落档**：检测结果写入本文件 `Architecture style` 字段；后续会话直接读取，避免重复扫描与漂移。

极致单一职责约束：

- 每个类只有一个变更理由。
- MVI：`Intent` 无逻辑、`Processor`/`Reducer` 为纯函数、`Effect` 只承载一次性副作用、`ViewModel`/`Store` 只做装配。
- MVVM：施加 MVI-lite 的 SRP 压力拆分胖 ViewModel；超复杂度阈值就地升级为 MVI，不改模块结构。

> **切换需确认（stop condition）**：已落档范式不得在未与用户确认时切换。若发现项目事实与落档值冲突，先停止并说明，请用户确认是否更新落档值。

## Package Structure Overlay

分包策略统一为 Package By Feature (PBF)，通用规则见 `.ai/project/references/package-structure.md`。本节只记录项目特化事实，未知项保留 `TBD`，由 AI 在任务开始前读取仓库确认后回填。

- Packaging strategy: `Package By Feature`（不可改为 layer-first）
- Modularization stage: `TBD`（`single-module PBF` / `multi-module` / `multi-module with api-impl split`）
- Feature root path pattern: `TBD`（如 `feature/{name}/` 或 `:feature:{name}:impl`）
- Feature api module pattern: `TBD`（如 `:feature:{name}:api`；未拆分时填 `feature/{name}/api` 包）
- Core module list: `TBD`（列出项目实际存在的 `:core:*`）
- Existing features: `TBD`（列出当前 feature 清单与 owner）
- Cross-feature communication mechanism: `TBD`（route 契约 / DI provider / 事件总线 / 统一路由表的具体实现类）
- Route registry entry: `TBD`
- Feature DI binding location: `TBD`
- Resource prefix policy: `TBD`（是否已启用 `resourcePrefix`）
- Package boundary enforcement: `TBD`（Konsist / ArchUnit / Lint 规则 / 仅人工 review）

项目特化硬规则：

- 新代码一律进入某个 feature root，不得新增 layer-first 顶层目录。
- 已有 layer-first 遗留代码保持原位，除非任务明确要求迁移；不做顺手重构。
- 迁移遗留代码到 PBF 结构时必须单独成 PR，与功能改动分开。
- 若项目尚未拆分 api / impl，仍需在 feature 内保留 `api` 包作为对外唯一出口，为后续模块化预留边界。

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
- Feature package: `{root_namespace}.feature.{feature}`，feature 名使用小写单数业务名词
- Feature module: `:feature:{feature}:api` / `:feature:{feature}:impl`
- Screen directory: `ui/{screen}/`，内含 `{Screen}Route.kt`、`{Screen}Screen.kt`、`{Screen}ViewModel.kt`、`{Screen}Contract.kt`、`component/`
- Feature DI module: `{Feature}Module`
- Feature entry point: `{Feature}EntryPoint` / `{Feature}Route`
- Cross-feature provider: `{Feature}{Capability}Provider`

## Resource Policy

- Resource names must follow existing prefix and naming conventions.
- 每个 feature 的资源必须带 feature 前缀（如 `order_title`），多模块下通过 `resourcePrefix` 在构建期强制校验。
- Feature 私有资源留在 feature 内，不放入全局 `res`。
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

