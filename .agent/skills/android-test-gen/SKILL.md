---
name: android-test-gen
description: Use when creating or repairing Android tests for ViewModels, use cases, repositories, mappers, Compose UI, or regression coverage.
role: test
---

# Android Test Generation / Android 测试生成

Use this skill when creating, repairing, or expanding Android tests for ViewModels, use cases, repositories, mappers, Compose UI, instrumentation behavior, or regression coverage.
当任务是为 ViewModel、UseCase、Repository、Mapper、Compose UI、instrumentation 行为或回归场景创建、修复或扩展 Android 测试时使用本 skill。

Always follow `AGENTS.md` first.
始终优先遵循 `AGENTS.md`。

## Test Priority / 测试优先级

1. Pure Kotlin unit tests / 纯 Kotlin 单元测试
2. ViewModel coroutine and Flow tests / ViewModel coroutine 与 Flow 测试
3. UseCase and mapper tests / UseCase 与 mapper 测试
4. Repository tests with fake data sources / 使用 fake data sources 的 Repository 测试
5. Compose UI or instrumentation tests for platform-dependent behavior / 面向平台相关行为的 Compose UI 或 instrumentation 测试

## Workflow / 工作流

1. Read existing tests, test utilities, fakes, fixtures, and Gradle test setup before writing new helpers. / 写新 helper 前先阅读现有测试、测试工具、fake、fixture 和 Gradle 测试配置。
2. Reuse project fakes, fixtures, rules, coroutine dispatchers, and assertion style. / 复用项目已有 fake、fixture、rule、coroutine dispatcher 和断言风格。
3. Cover relevant success, error, empty, boundary input, retry, cancellation, and permission cases. / 覆盖相关的 success、error、empty、boundary input、retry、cancellation 和 permission 场景。
4. Avoid real network, real login state, real external services, wall-clock timing, and unstable device assumptions. / 避免真实网络、真实登录态、真实外部服务、wall-clock timing 和不稳定设备假设。
5. Run focused tests and report exact commands and results. / 运行聚焦测试，并报告准确命令和结果。

## Determinism Rules / 确定性规则

- Control time, dispatchers, randomness, and external services. / 控制时间、dispatcher、随机性和外部服务。
- Prefer fake or in-memory data sources over mocks when project style allows it. / 项目风格允许时，优先使用 fake 或 in-memory data source，而不是 mock。
- Do not assert private implementation details when behavior assertions are possible. / 能断言行为时，不断言 private 实现细节。
- Test names should describe expected behavior. / 测试名称应描述预期行为。

## Checks / 检查项

- Tests are deterministic and isolated. / 测试确定且隔离。
- Assertions verify behavior, not incidental implementation. / 断言验证行为，而不是偶然实现。
- New test helpers are small and reusable only when there is real reuse. / 新测试 helper 保持小，只在真实复用时抽取。
- Focused verification command is documented. / 记录聚焦验证命令。
