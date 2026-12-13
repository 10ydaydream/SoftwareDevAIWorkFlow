# Obfuscation / 混淆安全规范（R8 / ProGuard）

本文件是 AI 生成 Android 代码时关于混淆的事实层约束。目标：**让 AI 生成的代码在 `minifyEnabled true`（开启 R8/ProGuard）的 release 构建下不会因类名、方法名、字段名被重命名或类被移除而崩溃。**

## 为什么 AI 生成的代码特别容易踩坑

混淆会重命名（rename）和缩减（shrink）代码。任何"不是通过正常调用链、而是按名称访问"的代码，都会在混淆后断掉：

- 序列化（JSON/XML）按字段名或类名映射 → 字段被改名 → 解析失败
- 反射 `Class.forName("com.x.Y")`、`obj.javaClass.simpleName` → 类/名被改 → `ClassNotFoundException`
- 通过 manifest、DI 容器、ViewModel 工厂、Room、WorkManager 按类名实例化 → 类被 shrink → 运行时崩溃
- JNI `native` 方法、WebView `@JavascriptInterface` → 方法名被改 → 链接失败
- 资源压缩 `shrinkResources` 按名称引用资源（如 `getIdentifier`、动态主题）→ 资源被删 → 显示异常

AI 生成代码时常写出"依赖字段名/类名"的写法，且默认不会加 `@Keep` 或 ProGuard 规则，因此必须在生成阶段就按本规范约束。

## 核心原则

1. **任何按名称被访问的类/方法/字段，必须保证混淆后仍可访问**：加 `@Keep` 注解，或在模块 `proguard-rules.pro` 加 `-keep`。
2. **序列化模型必须使用显式命名注解**，绝不依赖字段原始名：`@SerializedName`（Gson）、`@SerialName`（kotlinx.serialization / Moshi）、`@JsonClass(generateAdapter = true)`（Moshi）。
3. **禁止用类名/方法名/字段名做运行时逻辑**：不要 `Class.forName("...")` 硬编码、不要 `when(obj::class.simpleName)`、不要按字段名反射取值作为业务分支。
4. **优先编译期安全的写法**：kotlinx.serialization（开启 Gradle 插件，编译期生成序列化器）、`@Parcelize`、Hilt/Dagger 代码生成，比运行时反射更抗混淆。
5. **R8 full mode（`android.enableR8.fullMode=true`）更激进**：原本靠推断保留的项也会被移除，凡依赖推断的项都要显式 `-keep`。

## 场景与 keep 策略

### 1. JSON / XML 序列化模型

| 库 | 安全写法 |
| --- | --- |
| Gson | 模型类/字段加 `@SerializedName("xxx")`；若用反射模式（未指定 TypeAdapter），类需 `@Keep` 或 `-keep class com.x.model.** { *; }` |
| Moshi | 用 `@JsonClass(generateAdapter = true)` + `@Json(name="xxx")`；或用 `moshi-kotlin-codegen` 编译期生成，避免反射 |
| kotlinx.serialization | 加 `@Serializable` + `@SerialName("xxx")`；**必须应用 `org.jetbrains.kotlin.plugin.serialization` 插件**以编译期生成，否则反射模式需 `@Keep` |
| Jackson | `@JsonProperty("xxx")`；类 `@Keep` |

注意：基类/密封类（sealed）若被多态序列化，也需 `@Keep` 或 `-keep`。

### 2. 反射实例化的类

- **ViewModel**：通过 `ViewModelProvider.Factory` 按类名实例化，加 `@Keep` 或在 `proguard-rules.pro` 保留。
- **Room**：`@Entity`、`@Dao`、数据库类（`RoomDatabase` 子类）加 `@Keep`；或 `-keep class * extends androidx.room.RoomDatabase { *; }`。
- **WorkManager Worker**、**ContentProvider**、自定义 **View**、**BroadcastReceiver**：作为组件/工厂按名加载，加 `@Keep`。
- **自定义 `ViewHolder` / `DiffUtil.ItemCallback` 等纯内部类**无需保留（不被反射访问）。

### 3. AndroidManifest 组件

`Activity` / `Service` / `Receiver` / `Provider` 在 manifest 中声明。R8 在默认模式下一般会保留 manifest 引用，但 **full mode 或动态加载（如 `Context.startActivity(Intent(this, Class.forName(name)))`）下会丢**。统一建议：对需要按名启动的组件加 `@Keep`。

### 4. 依赖注入（Hilt / Dagger / Koin）

- **Hilt / Dagger**：生成的 `Dagger*`/`Hilt*` 代码一般安全，但 `@Inject` 构造、`@Module`、`@EntryPoint` 所在类被反射时建议 `@Keep`。
- **Koin**：模块里按类绑定，注入类若被 shrink 会失败。对 Koin 注入的类和 module 类加 `@Keep`，或 `-keep`。

### 5. 导航 / 路由 / 深链

- Navigation 的 `NavType` 反序列化 `Parcelable`/`Serializable` 参数、route 常量类、deep link 匹配类：保持类名稳定，加 `@Keep`。
- deep link 在 `AGENTS.md` 中已视为 API 契约，路由类名不要依赖混淆前名称。

### 6. Parcelable / Bundle / Intent extras / SavedStateHandle

- 用 `@Parcelize` 时编译器生成 `Creator`，一般安全；但把 `Parcelable` 当序列化载体跨进程/存 Bundle 时，类名参与写入，建议 `@Keep`。
- 用 `SavedStateHandle.get<T>("key")` 的 `T` 若为自定义类且经 Bundle 传递，加 `@Keep`。

### 7. JNI / Native

`native` 方法所在的类与方法名是 C/C++ 侧按名链接的，必须保留：

```proguard
-keepclasseswithmembernames class * {
    native <methods>;
}
```

### 8. WebView / JS Bridge

`@JavascriptInterface` 标注的方法会被 JS 按名调用，方法所在类与方法加 `@Keep`；或：

```proguard
-keepclassmembers class * {
    @android.webkit.JavascriptInterface <methods>;
}
```

### 9. 资源压缩（shrinkResources true）

按名称引用的资源（代码中 `resources.getIdentifier("name","drawable",pkg)`、动态主题/style、WebView 加载的 assets、远程配置的 layout 名）会被移除。用 `res/raw/keep.xml` 或带 `tools:keep` 的 values 保留：

```xml
<?xml version="1.0" encoding="utf-8"?>
<resources xmlns:tools="http://schemas.android.com/tools"
    tools:keep="@layout/remote_*,@drawable/dynamic_*" />
```

自定义 `attrs.xml` 的 `<declare-styleable>`、自定义 View 引用的 styleable 数组也要保留。

## 验证方式

生成或改动涉及上述场景的代码后，必须验证 release 构建：

```bash
./gradlew assembleRelease        # 或 bundleRelease
./gradlew lintVitalRelease
```

- 在开启混淆的设备/模拟器上冷启动并走通关键路径。
- 关注典型崩溃签名：
  - `ClassNotFoundException` / `NoClassDefFoundError` → 类被 shrink，需 `@Keep`/`-keep`
  - `NoSuchMethodException` / `NoSuchFieldException` → 反射成员被改名
  - `java.lang.RuntimeException: ... Missing type parameter` / `JsonDataException` → 序列化模型未显式命名
  - `UnsatisfiedLinkError` → JNI 方法被改名
  - 资源 `NotFoundException` → 资源被 shrink

若无法在本地跑 release 构建，必须在回复中**明确提示用户**：本项目开启混淆，需在 `assembleRelease` 下验证上述场景。

## 与项目规则的协调

- 新增的 `-keep` 规则统一加到对应模块的 `proguard-rules.pro`（或 `consumer-rules.pro` 供库模块），不要在多处重复。
- 若目标项目有特殊混淆策略（如 R8 full mode、第三方 SDK 要求），以 `project-rules.md` 的 `Obfuscation Overlay` 为准；未知项保留 `TBD`，让 AI 通过仓库事实确认。
- `@Keep` 注解优先于 `-keep` 规则（更局部、可随代码移动）；仅在需要按包/通配保留时用 `-keep`。
