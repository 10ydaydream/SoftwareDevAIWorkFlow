# Common Android Rules

这些规则适用于所有接入本工作流的 Android 项目。中文用于表达团队约束，英文保留稳定技术锚点。

本文件只记录跨项目通用规则，不写具体模块名、包名、route、API、埋点或业务约束。项目事实应写入 `project-rules.md` 和 `.ai/references/`。

## Architecture

- UI code 只负责 render state 和 emit events，不承载 business rules。
- ViewModel / Presenter 负责协调 UI State 和 User Events。
- Repository 隐藏 DataSource 细节，不向 UI 或 Domain 泄露实现。
- Domain logic 应该可以脱离 Android framework types 测试。
- DTO、Entity、Domain Model 不一致时必须有显式 mapper。
- Module dependency direction 必须稳定并记录在 `module-map.md`。

## Kotlin

- Prefer immutable state models。
- 有限状态优先使用 sealed interface / sealed class。
- 避免 unsafe assertion，显式处理 null。
- Coroutine dispatchers 应可注入，方便测试。
- Do not block main thread。

## Jetpack Compose

- State goes down; events go up。
- Composable 尽量保持 side-effect light。
- Side effects 使用 `LaunchedEffect`、`DisposableEffect` 或 lifecycle-aware collection。
- Preview 不依赖真实网络、数据库、登录态或设备服务。
- 必须覆盖 loading、empty、error、success states。

## Android Platform

- Flow、coroutine、observer 使用 lifecycle-aware APIs。
- Deferrable background work 使用 WorkManager。
- 涉及权限时检查 runtime permissions。
- 面向用户的状态流要考虑 configuration changes 和 process death。

## Dependencies

- 优先使用项目已有 libraries、helpers 和 patterns。
- 只有能降低真实复杂度或风险时才新增 dependency。
- 新 dependency 必须说明 purpose、alternatives considered、affected modules。

## Privacy and Security

- Never log credentials、tokens、passwords、precise location、private identifiers 或包含敏感数据的完整 request body。
- 不要把 secrets 写入源码、build scripts、resources、screenshots 或 test fixtures。
- 使用项目认可的 encryption、auth、secure storage helpers。

## Negation Protection

当用户或项目文档出现“不要、禁止、不能、避免、无需、保持不变、not allowed、do not modify”等表达时，把它当作 hard constraint。编辑前先列出 prohibited actions，并检查 plan 是否违反。
