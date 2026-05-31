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

## Testing

- Unit tests added/updated。
- ViewModel / Presenter tests added/updated。
- Platform behavior 变化时是否补 UI / instrumentation tests。
- Device-specific flows 是否记录 manual verification。

## Security and Privacy

- Logs 不包含 sensitive data。
- Code 或 fixtures 中没有 secrets。
- Network 和 storage changes 使用 approved helpers。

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

