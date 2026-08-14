---
name: android-test-gen
description: Use when creating or repairing Android tests for ViewModels, use cases, repositories, mappers, Compose UI, or regression coverage.
role: test
---
# Android 测试生成


## 测试优先级
1. 纯 Kotlin 单元测试
2. ViewModel coroutine 与 Flow 测试
3. UseCase 与 mapper 测试
4. 使用 fake data sources 的 Repository 测试
5. 面向平台相关行为的 Compose UI 或 instrumentation 测试

## 工作流
1. 写新 helper 前先阅读现有测试、测试工具、fake、fixture 和 Gradle 测试配置。
2. 复用项目已有 fake、fixture、rule、coroutine dispatcher 和断言风格。
3. 覆盖相关的 success、error、empty、boundary input、retry、cancellation 和 permission 场景。
4. 避免真实网络、真实登录态、真实外部服务、wall-clock timing 和不稳定设备假设。
5. 运行聚焦测试，并报告准确命令和结果。
## 确定性规则
- 控制时间、dispatcher、随机性和外部服务。
- 项目风格允许时，优先使用 fake 或 in-memory data source，而不是 mock。
- 能断言行为时，不断言 private 实现细节。
- 测试名称应描述预期行为。

## 检查项
- 测试确定且隔离。
- 断言验证行为，而不是偶然实现。
- 新测试 helper 保持小，只在真实复用时抽取。
- 记录聚焦验证命令。
