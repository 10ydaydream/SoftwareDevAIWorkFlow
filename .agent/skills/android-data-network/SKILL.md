---
name: android-data-network
description: Use when changing Android repositories, data sources, Room/DataStore storage, Retrofit/Ktor APIs, caching, synchronization, error mapping, or offline behavior.
role: dev
---

# Android Data and Network / Android 数据与网络

Use this skill when changing repositories, data sources, storage, network APIs, caching, synchronization, error mapping, offline-first behavior, or data model mapping.
当任务涉及 Repository、DataSource、存储、网络 API、缓存、同步、错误映射、离线优先或数据模型 mapping 时使用本 skill。

Always follow `AGENTS.md` first.
始终优先遵循 `AGENTS.md`。

## Layering / 分层

- UI must not call Retrofit, Room DAO, SDK clients, or raw data sources directly. / UI 不直接调用 Retrofit、Room DAO、SDK client 或原始数据源。
- Repository or project-approved abstractions own data access and source coordination. / Repository 或项目认可抽象负责数据访问和数据源协调。
- Domain layer should not depend on Retrofit, Room, Android UI framework, or vendor SDK implementation details. / Domain 层不依赖 Retrofit、Room、Android UI 框架或 vendor SDK 实现细节。
- Use explicit mapping between DTO, Entity, SDK object, Domain Model, and UI Model when shapes differ. / DTO、Entity、SDK 对象、Domain Model 和 UI Model 结构不同时使用显式 mapping。

## Local Storage / 本地存储

- Use the project's existing persistence stack. / 使用项目现有持久化方案。
- Prefer Room for structured relational storage when already used. / 项目已有 Room 时，结构化关系数据优先使用 Room。
- Prefer DataStore over SharedPreferences for new key-value persistence when the project supports it. / 项目支持时，新键值持久化优先使用 DataStore。
- Provide Room migrations for schema changes. / 数据库 schema 变化必须提供 Room migration。
- Use `@TypeConverter` or equivalent project patterns for complex persisted types. / 复杂持久化类型使用 `@TypeConverter` 或项目等价模式。

## Network / 网络

- Use the project's existing network stack, such as Retrofit, Ktor, OkHttp, Moshi, or Kotlinx Serialization. / 使用项目现有网络栈，如 Retrofit、Ktor、OkHttp、Moshi 或 Kotlinx Serialization。
- Do not invent API fields, endpoints, request bodies, response shapes, or headers. / 不编造 API 字段、端点、请求体、响应结构或 header。
- Treat API interfaces and schemas as contracts. / 将 API interface 和 schema 视为契约。
- Use existing interceptors for auth, logging, caching, and headers. / 使用现有 interceptor 处理认证、日志、缓存和 header。
- Avoid logging sensitive request or response bodies. / 避免记录敏感请求或响应正文。
- Implement retry, debounce, request de-duplication, and connectivity handling only when required by behavior and existing patterns. / 仅在行为需要且符合现有模式时实现重试、防抖、请求去重和网络状态处理。

## Caching and Sync / 缓存与同步

- Prefer project-approved cache invalidation and synchronization patterns. / 优先使用项目认可的缓存失效和同步模式。
- Document source of truth: remote, local database, memory cache, or combined strategy. / 明确记录数据事实来源：远端、本地数据库、内存缓存或组合策略。
- Use Flow or equivalent observable streams for reactive local data when already used. / 项目已有时，本地响应式数据使用 Flow 或等价流。
- Keep offline-first behavior explicit and tested when introduced. / 引入离线优先行为时明确建模并测试。

## Error Handling / 错误处理

- Standardize errors through existing error types and mappers. / 通过现有错误类型和 mapper 统一错误。
- Do not return raw exceptions directly to UI. / 不直接把 raw exception 返回 UI。
- Preserve cancellation semantics for coroutines. / 保持 coroutine cancellation 语义。
- Map technical failures to user-facing states at the state holder boundary. / 在状态持有者边界将技术失败映射为用户可见状态。

## Obfuscation / 混淆安全

数据层是混淆崩溃的高发区，生成代码必须遵守 `.ai/references/obfuscation.md`：

- 数据模型（DTO / Entity / SDK object / UI Model）用于序列化时，必须加显式命名注解：`@SerializedName`（Gson）、`@SerialName`（kotlinx.serialization / Moshi）、`@JsonClass(generateAdapter = true)`（Moshi）。 / Models used in serialization must carry explicit name annotations.
- 若使用 Gson 反射模式或 kotlinx.serialization 未开启插件，序列化模型类必须 `@Keep` 或 `-keep`，否则混淆后字段名改变导致解析失败。 / Reflective serialization needs `@Keep` or `-keep`.
- Room 的 `@Entity`、`@Dao`、数据库类（`RoomDatabase` 子类）加 `@Keep`；或用 `-keep class * extends androidx.room.RoomDatabase { *; }`。 / Keep Room entities, DAOs, and database class.
- Retrofit / Ktor 接口的方法名由框架按反射调用，接口类加 `@Keep` 或 `-keep interface com.x.api.** { *; }`。 / Keep API interfaces.
- 统一错误类型、枚举若参与序列化/跨进程传递，也要 `@Keep`。 / Enums/error types passed by serialization need `@Keep`.

## Verification / 验证

- Add mapper and use case unit tests for transformation logic. / 转换逻辑添加 mapper 和 use case 单元测试。
- Add repository tests with fake data sources for source coordination. / 数据源协调添加使用 fake data source 的 Repository 测试。
- Use integration or instrumentation tests for real database migrations when project tooling supports it. / 工具支持时，对真实数据库 migration 使用集成或 instrumentation 测试。

