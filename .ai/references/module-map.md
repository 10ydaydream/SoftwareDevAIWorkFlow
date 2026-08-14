# Module Map Template

保持本文件实时更新。AI 在修改 module dependencies 或新增文件前必须先读这里。

模块划分遵循 Package By Feature，完整分包与解耦规则见 [`package-structure.md`](package-structure.md)。

## Module Table

| Module | Responsibility | Allowed dependencies | Forbidden dependencies | Owner |
| --- | --- | --- | --- | --- |
| `:app` | App assembly、DI wiring、NavHost 组装、进程级配置 | `:feature:*:api`、`:feature:*:impl`、`:core:*` | 任何业务规则实现 | `{owner}` |
| `:core:designsystem` | Theme、design tokens、无业务语义组件 | AndroidX Compose、resources | Network、database、domain、feature modules | `{owner}` |
| `:core:ui` | 带业务语义的通用 UI、通用状态容器 | `:core:designsystem`、`:core:domain` | Network、database、feature modules | `{owner}` |
| `:core:domain` | 跨 feature domain models、use cases、repository interfaces | Kotlin stdlib、coroutines | Android UI、Retrofit、Room、feature modules | `{owner}` |
| `:core:data` | 跨 feature repository implementations、mapper composition | `:core:domain`、network/local modules | Feature modules、UI layer | `{owner}` |
| `:core:network` | HTTP client、API services、network error primitives | Retrofit/Ktor/serialization | Feature modules | `{owner}` |
| `:core:database` | Room/database primitives、DAO wiring、migrations | AndroidX Room、SQL drivers | Feature modules、UI layer | `{owner}` |
| `:core:common` | Common Kotlin utilities、result/error types、dispatchers | Kotlin stdlib、coroutines | Android UI、feature modules | `{owner}` |
| `:core:testing` | Test fakes、fixtures、rules、test dispatchers | Test libraries | Production-only implementations | `{owner}` |
| `:feature:{name}:api` | 对外契约：route、entry point、能力接口、跨 feature 最小 model | `:core:domain`、`:core:common` | 任何 `:feature:*:impl`、UI 实现、data 实现、DTO/Entity/SDK 类型 | `{owner}` |
| `:feature:{name}:impl` | Feature 私有 UI、state holder、domain、data、navigation、DI | `:core:*`、自身 `api`、其他 feature 的 `api`（需登记） | 其他 `:feature:*:impl` | `{owner}` |

## Dependency Rules

- 新增 module 前先在这里登记。
- 每一个 cross-feature dependency 都必须记录 reason 和 owner。
- 如果 AI 需要一个未列出的 dependency，必须停止并说明请求，不能直接编辑。
- `:core:*` 不得依赖 `:feature:*`。
- `:data:*` 不得依赖 UI 或 feature implementation。
- feature 私有 UI component 和资源应留在 feature 内；两个以上真实调用方需要复用时，再迁移到 `:core:ui`。

## Feature Decoupling Rules

保证功能模块完全解耦的结构性约束，违反任一条视为架构缺陷。

- `:feature:a:impl` 只能依赖 `:feature:b:api`，任何 `impl -> impl` 依赖一律禁止。
- feature 之间的通信只允许四种方式：route 契约、`api` 能力接口 + DI 注入、`:core:*` 共享下沉、`:core:common` 应用级事件。
- 只有 `:app` 可以同时看到多个 `impl`，并且只做装配，不写业务逻辑。
- feature 内类型默认 `internal`，`public` 符号必须登记到下方 Public Surface Registry。
- `:core:*` 中不得出现带 feature 名的类型；出现即视为伪解耦，需要退回 feature `api`。
- 单模块项目无法用 `internal` 隔离时，必须启用静态检查拦截跨 feature import。

## Public Surface Registry

登记每个 feature 对外暴露的 public 符号。建议单 feature 不超过 5 个，超出需在 Reason 中说明。每个符号必须填 Purpose（一句话职责）；类的详细职责与用法见 [`key-classes.md`](key-classes.md)。

| Feature | Public symbol | Kind | Purpose (1 行) | Consumers | Reason | Owner |
| --- | --- | --- | --- | --- | --- | --- |
| `{feature}` | `{Symbol}` | route / entry / provider / model | `{一句话职责}` | `{consumer_features}` | `{reason}` | `{owner}` |

## Cross-Feature Dependency Log

| From | To (api only) | Communication type | Reason | Approved by | Date |
| --- | --- | --- | --- | --- | --- |
| `{feature_a}` | `{feature_b}:api` | route / provider / event | `{reason}` | `{approver}` | `{date}` |

## Sink Log

记录从 feature 下沉到 `:core:*` 的代码，用于回溯抽象是否成立。

| Symbol | From feature | To module | Real callers | Date |
| --- | --- | --- | --- | --- |
| `{Symbol}` | `{feature}` | `:core:{module}` | `{count} - {list}` | `{date}` |

## Common Entry Points

- App entry: `{main_activity_or_application}`
- Navigation root: `{navigation_root}`
- DI root: `{di_root}`
- Design system theme: `{theme_entry}`
- Test fakes: `{test_fakes_path}`

## Project Build Commands

```bash
./gradlew test
./gradlew lint
./gradlew assembleDebug
```

Windows、flavors 或 CI variants 可按项目实际情况调整。
