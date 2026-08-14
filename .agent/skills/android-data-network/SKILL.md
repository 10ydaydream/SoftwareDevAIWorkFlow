---
name: android-data-network
description: Use when changing Android repositories, data sources, Room/DataStore storage, Retrofit/Ktor APIs, caching, synchronization, error mapping, or offline behavior.
role: dev
---
# Android 数据与网络



## 分层
- UI 不直接调用 Retrofit、Room DAO、SDK client 或原始数据源。
- Repository 或项目认可抽象负责数据访问和数据源协调。
- Domain 层不依赖 Retrofit、Room、Android UI 框架或 vendor SDK 实现细节。
- DTO、Entity、SDK 对象、Domain Model 和 UI Model 结构不同时使用显式 mapping。
## 本地存储
- 使用项目现有持久化方案。
- 项目已有 Room 时，结构化关系数据优先使用 Room。
- 项目支持时，新键值持久化优先使用 DataStore。
- 数据库 schema 变化必须提供 Room migration。
- 复杂持久化类型使用 `@TypeConverter` 或项目等价模式。

## 网络
- 使用项目现有网络栈，如 Retrofit、Ktor、OkHttp、Moshi 或 Kotlinx Serialization。
- 不编造 API 字段、端点、请求体、响应结构或 header。
- 将 API interface 和 schema 视为契约。
- 使用现有 interceptor 处理认证、日志、缓存和 header。
- 避免记录敏感请求或响应正文。
- 仅在行为需要且符合现有模式时实现重试、防抖、请求去重和网络状态处理。
## 缓存与同步
- 优先使用项目认可的缓存失效和同步模式。
- 明确记录数据事实来源：远端、本地数据库、内存缓存或组合策略。
- 项目已有时，本地响应式数据使用 Flow 或等价流。
- 引入离线优先行为时明确建模并测试。
## 错误处理
- 通过现有错误类型和 mapper 统一错误。
- 不直接把 raw exception 返回 UI。
- 保持 coroutine cancellation 语义。
- 在状态持有者边界将技术失败映射为用户可见状态。
## 混淆安全
- 数据模型（DTO / Entity / SDK object / UI Model）用于序列化时，必须加显式命名注解：`@SerializedName`（Gson）、`@SerialName`（kotlinx.serialization / Moshi）、`@JsonClass(generateAdapter = true)`（Moshi）。 / Models used in serialization must carry explicit name annotations.
- 若使用 Gson 反射模式或 kotlinx.serialization 未开启插件，序列化模型类必须 `@Keep` 或 `-keep`，否则混淆后字段名改变导致解析失败。
- Room 的 `@Entity`、`@Dao`、数据库类（`RoomDatabase` 子类）加 `@Keep`；或用 `-keep class * extends androidx.room.RoomDatabase { *; }`。
- Retrofit / Ktor 接口的方法名由框架按反射调用，接口类加 `@Keep` 或 `-keep interface com.x.api.** { *; }`。 / Keep API interfaces.
- 统一错误类型、枚举若参与序列化/跨进程传递，也要 `@Keep`。

## 验证
- 转换逻辑添加 mapper 和 use case 单元测试。
- 数据源协调添加使用 fake data source 的 Repository 测试。
- 工具支持时，对真实数据库 migration 使用集成或 instrumentation 测试。

