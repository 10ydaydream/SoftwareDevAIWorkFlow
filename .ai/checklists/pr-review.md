# PR Review Checklist

用于准备或审查 Android PR。

## Summary

- 这个 PR 解决什么用户问题或开发问题？
- 哪些 modules changed？
- 这是 feature、bug fix、refactor、test-only change 还是 documentation change？

## Correctness

- Acceptance criteria 是否覆盖？
- Edge cases 是否覆盖？
- Error handling 是否用户可感知且 telemetry-safe？
- 相关时是否处理 feature flags、login state、permissions、offline states？

## Architecture

- Module boundaries 是否被遵守？
- Dependencies 是否符合 `module-map.md`？
- 新 abstraction 是否由真实复用或复杂度降低支撑？
- 是否避免 unrelated churn？
- 改动是否越过 goal brief 的 `out of scope`？越界部分是否已拆到独立 PR？

## Package Structure

- 改动是否集中在单个 feature root？跨多个 feature 的改动是否有说明？
- 是否引入 layer-first 顶层目录或无职责的通用包？
- 新增 `public` 符号是否必要，并已登记到 `module-map.md` 的 Public Surface Registry？
- 是否存在 `impl -> impl` 的跨 feature 依赖？
- `:core:*` 中是否出现带 feature 名的类型（伪解耦）？
- 下沉到 `:core:*` 的代码是否满足 Rule of Three，并记录到 Sink Log？
- 分包迁移是否与行为改动混在同一个 PR？
- 该 feature 是否仍然可以被"删除一个目录 + 移除一处注册"完整移除？

## Testing

- Unit tests added/updated。
- ViewModel / Presenter tests added/updated。
- Platform behavior 变化时是否补 UI / instrumentation tests。
- Device-specific flows 是否记录 manual verification。

## Security and Privacy

- Logs 不包含 sensitive data。
- Code 或 fixtures 中没有 secrets。
- Network 和 storage changes 使用 approved helpers。

## Obfuscation / 混淆安全

- 涉及序列化、反射、DI、manifest 组件注册、JNI、WebView 的改动，是否保证混淆（`minifyEnabled true`）后仍可被按名访问？
- 新增的序列化模型是否有显式命名注解（`@SerializedName` / `@SerialName`）？
- 是否新增了 `@Keep` 注解或 `proguard-rules.pro` 的 `-keep` 规则？规则是否加在正确模块的 `proguard-rules.pro`/`consumer-rules.pro`？
- `shrinkResources true` 时，动态引用的资源是否用 `res/raw/keep.xml` 或 `tools:keep` 保留？
- release 构建（`assembleRelease`/`bundleRelease`）是否已在开启混淆下验证关键路径？

## Documentation

- Ownership 或 dependencies 变化时更新 `module-map.md`。
- Contracts 变化时更新 `api-contracts.md`。
- 发现新的重复 pattern / anti-pattern 时更新 `conventions.md`。

## PR Output Template

```md
Summary:
- {summary}

Changed modules:
- {module_list}

Verification:
- {commands_or_manual_checks}

Risks:
- {risk_or_none}

Rollback:
- {rollback_plan}
```

