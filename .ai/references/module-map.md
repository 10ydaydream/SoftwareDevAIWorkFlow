# Module Map Template

保持本文件实时更新。AI 在修改 module dependencies 或新增文件前必须先读这里。

## Module Table

| Module | Responsibility | Allowed dependencies | Forbidden dependencies | Owner |
| --- | --- | --- | --- | --- |
| `:app` | App assembly、DI wiring、top-level navigation | `:feature:*`, `:core:*` | Data source internals | `{owner}` |
| `:core:ui` | Shared UI components、theme、design tokens | AndroidX Compose、resources | Network、database、feature modules | `{owner}` |
| `:core:domain` | Domain models、use cases、repository interfaces | Kotlin stdlib、coroutines | Android UI、Retrofit、Room | `{owner}` |
| `:core:data` | Repository implementations、mapper composition | `:core:domain`、network/local modules | Feature modules | `{owner}` |
| `:core:network` | HTTP client、API services、network error primitives | Retrofit/Ktor/serialization | Feature modules | `{owner}` |
| `:feature:{name}` | Feature UI、state、navigation entry | `:core:ui`、`:core:domain` | 其他 feature modules，除非明确记录 | `{owner}` |

## Dependency Rules

- 新增 module 前先在这里登记。
- 每一个 cross-feature dependency 都必须记录 reason 和 owner。
- 如果 AI 需要一个未列出的 dependency，必须停止并说明请求，不能直接编辑。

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

