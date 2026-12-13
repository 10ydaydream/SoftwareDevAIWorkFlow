# Package Structure - Package By Feature (PBF)

本文件是**代码分包组织的唯一事实来源**，在 `architecture.md` 定义的分层之上，规定"文件应该放在哪里、能被谁看见、什么时候可以下沉共享"。

分层（Layering）回答"职责怎么切"，分包（Packaging）回答"边界怎么落地"。两者缺一，模块化都只是形式上的。

`architecture.md` 描述分层与依赖方向，本文件描述目录、包名、可见性与解耦机制。两者冲突时以本文件的分包结论为准，并同步修正 `architecture.md`。

## 术语 / Terminology

| 术语 | 含义 |
| --- | --- |
| PBF (Package By Feature) | 顶层按业务功能切分，功能内部再分层。**本项目默认且强制** |
| PBL (Package By Layer) | 顶层按技术层切分（`ui/`、`data/`、`model/` 在根目录）。**默认禁止** |
| Feature | 可独立描述的业务能力单元，具备明确入口、状态、数据依赖和 owner |
| Feature Root | 一个 feature 的根包或根模块，是该功能的物理边界 |
| Public Surface | feature 对外暴露的最小符号集合，其余一律不可见 |
| 下沉 (Sink) | 把 feature 内的代码移动到 `:core:*` 供多方复用 |

## 核心原则 / Core Principles

按优先级排列，冲突时高优先级胜出。

1. **Feature First, Layer Second**：顶层目录是业务功能，层次结构存在于 feature 内部。
2. **内聚优先于复用**：宁可两个 feature 各留一份相似代码，也不要过早抽出一个被两边共同修改的共享类。重复是可控成本，错误的耦合是不可控成本。
3. **默认最小可见性**：feature 内所有类型默认 `internal`，只有进入 `api` 层的符号才是 `public`。
4. **禁止 feature 横向依赖**：feature 之间不允许直接依赖实现，只能通过 api 契约、core 下沉或 DI 注入通信。
5. **包结构与模块结构同构**：包路径必须与未来的模块路径一一对应，让"包 → 模块"的提升等价于目录移动。
6. **一次功能改动落在一个 feature 目录内**：如果实现一个需求需要修改三个 feature 目录，说明 feature 划分或依赖方向有问题。

### 验收判据 / Definition of Done

> **删除一个功能的成本 = 删除一个目录 + 移除一处注册。**

如果做不到，说明该 feature 尚未完全解耦。这条判据用于 review 时快速判断分包是否达标。

## 标准骨架 / Standard Skeleton

### 单模块项目 / Single Module

尚未模块化的项目，先用 PBF 包结构落地边界。包名结构必须与多模块结构对齐。

```text
com.example.app
├── feature/
│   ├── home/
│   │   ├── api/                 # public：唯一对外出口
│   │   ├── ui/                  # internal
│   │   ├── domain/              # internal
│   │   ├── data/                # internal
│   │   ├── navigation/          # internal
│   │   └── di/                  # internal
│   ├── order/
│   └── profile/
├── core/
│   ├── designsystem/            # 主题、token、无业务语义组件
│   ├── ui/                      # 带业务语义的通用 UI
│   ├── domain/                  # 跨 feature 业务模型、UseCase、Repository 接口
│   ├── data/                    # 跨 feature Repository 实现
│   ├── network/
│   ├── database/
│   ├── common/                  # 无业务语义的工具、Result、Dispatcher
│   └── testing/
├── navigation/AppNavHost.kt     # 组装各 feature 的 route
├── di/AppModule.kt              # 绑定各 feature 的 DI
└── MainActivity.kt
```

### 多模块项目 / Multi Module

```text
:app                             # 唯一同时可见所有 impl 的模块
:feature:home:api                # 契约：route、对外 model、能力接口
:feature:home:impl               # 实现：ui / domain / data / navigation / di
:feature:order:api
:feature:order:impl
:feature:profile:api
:feature:profile:impl
:core:designsystem
:core:ui
:core:domain
:core:data
:core:network
:core:database
:core:common
:core:testing
```

依赖方向：

```text
                    :app
        ┌─────────────┼─────────────┐
        v             v             v
 :feature:a:impl  :feature:b:impl  :feature:c:impl
        │             │             │
        │  只允许 ───> :feature:b:api（跨 feature 时）
        v             v             v
              :core:*（单向被依赖）
```

硬性约束：

- `:feature:a:impl` **只能**依赖 `:feature:b:api`，**永远不能**依赖 `:feature:b:impl`。
- `:feature:*:api` 只依赖 `:core:domain` / `:core:common`，不依赖任何 UI 实现或数据实现。
- `:core:*` 不依赖任何 `:feature:*`。
- `:app` 是唯一负责"把 impl 装配起来"的地方：DI 绑定 + NavHost 组装 + 启动配置。

只有 `:app` 知道全部实现，其余模块只知道契约。这是"完全解耦"的结构性保证，而不是靠约定自觉。

### 何时拆 api / impl

不是所有 feature 都需要拆。判定：

| 场景 | 结构 |
| --- | --- |
| 该 feature 从不被其他 feature 引用 | 只保留 `:feature:x`（单模块），内部留 `api` 包备用 |
| 存在跨 feature 跳转或能力调用 | 拆 `:feature:x:api` + `:feature:x:impl` |
| 需要按需交付、动态化、独立编译 | 必须拆 |

## Feature 内部结构 / Inside a Feature

feature 内部**先按屏幕（screen）分，再按层分**，避免所有 ViewModel 堆在同一个 `ui/` 下。

```text
feature/order/
├── api/
│   ├── OrderRoute.kt                  public  路由常量 + 导航扩展函数
│   ├── OrderEntryPoint.kt             public  对外入口（Composable / Fragment factory）
│   ├── OrderStatusProvider.kt         public  对外能力接口（供其他 feature 注入）
│   └── model/OrderSummary.kt          public  跨 feature 必需的最小模型
├── ui/
│   ├── list/
│   │   ├── OrderListScreen.kt         internal  纯渲染
│   │   ├── OrderListRoute.kt          internal  DI + state 收集 + effect 处理
│   │   ├── OrderListViewModel.kt      internal
│   │   ├── OrderListContract.kt       internal  UiState / UiEvent / Effect
│   │   └── component/                 internal  仅本屏使用的组件
│   └── detail/
│       └── ...
├── domain/
│   ├── model/Order.kt                 internal
│   ├── repository/OrderRepository.kt  internal  接口
│   └── usecase/GetOrderListUseCase.kt internal
├── data/
│   ├── OrderRepositoryImpl.kt         internal
│   ├── remote/OrderApi.kt             internal
│   ├── remote/dto/OrderDto.kt         internal
│   ├── local/OrderDao.kt              internal
│   ├── local/entity/OrderEntity.kt    internal
│   └── mapper/OrderMappers.kt         internal
├── navigation/OrderNavGraph.kt        internal
└── di/OrderModule.kt                  internal
```

> **MVI / MVVM 屏内文件清单**：无论采用哪种范式，每个屏幕目录自包含。MVI 在 MVVM 基础上把 `Contract` 进一步拆分为职责单一的文件：
>
> ```text
> ui/{screen}/
> ├── {Screen}Route.kt          internal  DI + state 收集 + effect 处理
> ├── {Screen}Screen.kt         internal  纯渲染
> ├── {Screen}ViewModel.kt      internal  MVI Store / MVVM 状态持有者（只装配）
> ├── {Screen}Contract.kt       internal  MVVM：UiState/UiEvent/Effect
> │   └─ 或 MVI 拆为：
> ├── {Screen}Intent.kt         internal  sealed 意图（无逻辑）
> ├── {Screen}State.kt          internal  不可变全量状态
> ├── {Screen}Effect.kt         internal  sealed 一次性副作用
> ├── {Screen}Processor.kt      internal  纯函数 reduce(State, Intent) -> (State, Effects)
> └── component/                internal  仅本屏使用的组件
> ```
>
> 选择哪种拆分由 `.ai/project/rules/project-rules.md` 的 `Architecture style` 决定（见 `architecture.md` 的 Architecture Auto-Detection）。复杂度超阈值的 MVVM 屏可就地升级为上述 MVI 拆分，不改模块结构。

规则：

- 每个屏幕目录自包含 `Screen` + `Route` + `ViewModel` + `Contract` + `component/`，屏幕之间不互相引用私有组件。
- `domain/` 与 `data/` 是 **feature 私有**的，不是全局层。只服务本 feature 的 `Order` 模型不放进 `:core:domain`。
- feature 内部禁止再出现 `utils/`、`common/`、`base/`、`helper/`、`manager/` 这类无职责包名；工具函数就近放在使用它的文件或所属层内。
- 只被一个屏幕使用的组件放 `ui/{screen}/component/`；被两个以上屏幕使用的放 `ui/component/`；被两个以上 feature 使用的才考虑下沉。

## Feature 内分层职责与依赖方向 / Layering Responsibilities

feature 内部 `ui` / `domain` / `data` 三层不是装饰，而是**编译期可验证的单向依赖边界**。规则：

- 调用链 **单向向下，不可反向**：`ui → domain → data`。
- `ui` 只依赖 `domain`（UseCase、领域模型、Ui 状态）；不接触任何 Retrofit / Room / SDK 类型。
- `domain` 不依赖任何 Android 框架、网络库、数据库库；`data` 反过来依赖 `domain` 定义的接口（依赖倒置）。
- `data` 对外隐藏：Repository 实现、DataSource、DTO、Entity、Mapper 一律不出现在 `api` 层，也不被其他 feature 直接 import。

单向调用链示意：

```text
Presentation          Domain              Data
  ↓                     ↓                   ↑
ViewModel  ──────→  UseCase  ──────→  Repository(impl)
  ↑                         ↑                  ↓
UiState                   Repository(接口)    DataSource / Mapper
                                    ↓
                               Retrofit / Room / DataStore
```

各层职责边界：

| 层级 | 依赖什么 | 被谁依赖 | 关键约束 |
| --- | --- | --- | --- |
| Presentation（ui） | domain（UseCase + UiState + 屏幕状态） | 无 | 不含业务逻辑，只负责渲染与事件转发 |
| Domain | 无外部依赖（仅标准库 / Kotlin） | Presentation、Data | 不感知 Android 框架、网络、数据库 |
| Data | domain（Repository 接口） | 无（对外隐藏） | Repository 接口必须定义在 domain 层 |

## 关键设计决策 / Key Decisions

### Repository 接口位置：必须在 domain 层

接口定义在 `domain/`，`data/` 实现它。若反过来把接口放进 `data/`，Domain 就会依赖 Data，违反依赖倒置（DIP）。

```kotlin
// ✅ domain/repository/UserRepository.kt
interface UserRepository {
    suspend fun getUser(id: Long): Result<User>
}

// ✅ data/ 实现它
class UserRepositoryImpl(
    private val api: UserApi,
    private val dao: UserDao
) : UserRepository { /* ... */ }
```

### UseCase 何时需要

不要为每个 Repository 方法都建一个 UseCase。只有存在**业务编排**才值得——串联多个操作、包含校验、跨 Repository 协作、可独立测试的业务规则。

```kotlin
// ❌ 简单透传，不需要 UseCase
class GetUserUseCase(private val repo: UserRepository) {
    suspend operator fun invoke(id: Long) = repo.getUser(id)
}

// ✅ 有业务流程，值得创建 UseCase
class LoginUseCase(
    private val repo: UserRepository,
    private val prefs: SharedPreferencesManager
) {
    suspend operator fun invoke(username: String, password: String) {
        require(username.isNotEmpty())
        val user = repo.login(username, password)
        prefs.saveToken(user.token)
    }
}
```

### Model / DTO 组织与数据流

domain 用纯 Kotlin `data class`（无 Android 依赖）；data 用 DTO / Entity；通过 Mapper 转换。三层模型互不污染。

```text
Retrofit Response → UserDto → [Mapper] → User(domain) → [Mapper] → UserUiState(presentation)
Room Entity       → UserEntity → [Mapper] → User(domain)
```

## Public Surface 白名单 / Visibility Policy

feature 内允许 `public` 的**只有**以下四类：

1. 路由常量与导航入口函数
2. 对外入口 Composable / Fragment factory
3. 对外能力接口（由 impl 实现、通过 DI 提供）
4. 跨 feature 必需的契约模型（不得包含 DTO、Entity、SDK 类型）

其余一律 `internal`，仅本文件使用的一律 `private`。

**Public 预算**：单个 feature 的 public 符号建议不超过 5 个。超出时必须在 `module-map.md` 记录符号名与理由，否则视为边界失控。

约束：

- `api` 层不得出现 `Dto`、`Entity`、`Response`、`Po`、Retrofit / Room / SDK 类型。
- `api` 层不得依赖 `impl` 中的任何类型。
- 单模块项目无法用 `internal` 强制隔离时，必须通过 Konsist / ArchUnit / Lint 规则拦截跨 feature import（见"自动化校验"）。

## 跨 Feature 通信 / Cross-Feature Communication

只允许以下四种方式：

| 方式 | 适用场景 | 实现要点 |
| --- | --- | --- |
| 路由跳转 | A 需要打开 B 的页面 | A 依赖 `:feature:b:api` 的 route 常量；或统一注册到 `:core:navigation` 路由表，A 只认字符串契约 |
| 能力接口 + DI | A 需要 B 的行为或数据 | B 在 `api` 定义接口，`impl` 实现并在 `:app` 绑定，A 注入接口 |
| 共享领域下沉 | A、B 共用业务规则或数据源 | 下沉到 `:core:domain` + `:core:data`，双方都依赖 core |
| 应用级事件 | 弱耦合通知、无返回值 | 通过 `:core:common` 的事件分发器，事件模型定义在 core |

明确禁止：

- `:feature:a:impl` 依赖 `:feature:b:impl`。
- 直接 import 另一个 feature 的 internal 类型。
- **伪解耦**：把 B 的业务模型搬进 `:core:common` 只为让 A 能引用。core 中出现带 feature 名字的类型即视为违规。
- 反射、字符串类名、`Class.forName` 跨 feature 调用。
- 通过 `:app` 层写"胶水业务逻辑"绕开边界；`:app` 只做装配，不写业务规则。

## 共享下沉规则 / Sink Rules

### 何时下沉

| 真实调用方数量 | 处置 |
| --- | --- |
| 1 | 留在 feature 内，**禁止**下沉。不做预先抽象 |
| 2 | 保留两份或下沉均可，需在 PR 中说明选择理由 |
| ≥3，或属于平台/契约边界 | 下沉到 `:core:*`，并更新 `module-map.md` |

"真实调用方"指已经存在的代码，不包括"以后可能会用"。

### 下沉到哪里

| 内容 | 目标 |
| --- | --- |
| 主题、颜色、间距、字体、无业务语义组件 | `:core:designsystem` |
| 带业务语义的通用 UI（如通用空态、通用列表容器） | `:core:ui` |
| 跨 feature 业务模型、UseCase、Repository 接口 | `:core:domain` |
| 跨 feature Repository 实现、数据源组合 | `:core:data` |
| HTTP client、拦截器、网络错误原语 | `:core:network` |
| DB 实例、迁移、通用 DAO 基础设施 | `:core:database` |
| Result / Error 类型、Dispatcher、无业务语义工具 | `:core:common` |
| Fake、Fixture、测试规则 | `:core:testing` |

### 禁止下沉

- 只被一个 feature 使用的代码。
- 携带 feature 专有业务规则的类型。
- 命名中含具体 feature 名的类（如 `core/common/OrderPriceCalculator.kt`）。
- 为了"以后可能复用"而下沉的代码。

## 命名与映射 / Naming and Mapping

模块名、包名、目录必须三者一一对应：

```text
模块  :feature:order:impl
目录  feature/order/impl/src/main/kotlin/com/example/feature/order/
包名  com.example.feature.order
资源  resourcePrefix = "order_"
```

规则：

- 一个 feature 只有一个 namespace，不允许一个包下混放两个 feature。
- feature 目录名使用小写单数业务名词：`order`、`profile`、`search`。禁止 `orders`、`orderModule`、`OrderFeature`。
- 文件命名沿用 `project-rules.md` 的 Naming Defaults：`{Screen}Screen.kt`、`{Screen}ViewModel.kt`、`{Screen}Contract.kt`、`{Verb}{Noun}UseCase.kt`、`{Noun}RepositoryImpl.kt`。
- 资源必须带 feature 前缀：`order_title`、`order_ic_status`。多模块项目在 `build.gradle.kts` 中设置 `resourcePrefix`，让构建期强制校验。
- feature 私有资源留在 feature 内，不进全局 `res`。
- DI module 命名 `{Feature}Module`，安装点与 feature 生命周期一致，不使用全局 Singleton 承载 feature 私有依赖。

## 新建文件决策树 / File Placement Decision Tree

AI 新建任何文件前必须走完这棵树。

```text
新建文件
│
├─ 它是否只服务于某一个业务功能？
│   │
│   ├─ 是 ──> 放进该 feature root，可见性默认 internal
│   │         ├─ 屏幕相关（UI / 状态 / 事件）──> feature/{f}/ui/{screen}/
│   │         ├─ 业务规则 / 领域模型 ────────> feature/{f}/domain/
│   │         ├─ 数据访问 / DTO / mapper ───> feature/{f}/data/
│   │         ├─ 路由定义 ─────────────────> feature/{f}/navigation/
│   │         └─ 依赖绑定 ─────────────────> feature/{f}/di/
│   │
│   └─ 否 ──> 当前是否已存在 ≥2 个真实调用方？
│             ├─ 否 ──> 仍然放在当前 feature 内，不预先抽象
│             └─ 是 ──> 按"下沉到哪里"表选择 :core:* 模块
│                       并同步更新 module-map.md
│
└─ 它是否需要被其他 feature 直接引用？
    ├─ 否 ──> internal（或 private）
    └─ 是 ──> 放进 feature 的 api 层，声明为 public
              必须停止并向用户确认，且记录到 module-map.md
```

## 反模式 / Anti-Patterns

### 顶层按层分包（PBL）

Bad：

```text
com.example.app/
├── ui/          # 30 个 Activity 混在一起
├── viewmodel/   # 30 个 ViewModel 混在一起
├── model/
└── repository/
```

Good：

```text
com.example.app/feature/{order,profile,search}/...
```

修改一个功能需要在 4 个顶层目录之间来回跳转，就是分包失败的信号。

### 上帝包

Bad：`utils/`、`common/`、`helpers/`、`base/`、`manager/`、`models/` 作为通用垃圾桶。

Good：工具函数就近放在使用方所在层；确需共享的按职责放进 `:core:common` 的具名子包（如 `core/common/result/`、`core/common/dispatcher/`）。

### Feature 之间直接依赖实现

Bad：

```kotlin
// feature/order/ui/OrderListViewModel.kt
import com.example.feature.profile.data.ProfileRepositoryImpl
```

Good：

```kotlin
// feature/order/ui/OrderListViewModel.kt
import com.example.feature.profile.api.ProfileInfoProvider   // 注入接口
```

### 伪解耦：借道 core 中转

Bad：`core/common/OrderStatusHelper.kt`（core 里出现 feature 名）。

Good：能力留在 `:feature:order:api`，通过 DI 暴露给调用方。

### 提前抽象

Bad：只有一个调用方就把组件下沉到 `:core:ui`，后续两个 feature 为了各自需求反复往里加参数。

Good：先在 feature 内实现，出现第二个真实调用方时再评估，第三个时下沉。

### Public 泛滥

Bad：feature 内所有类都是默认 `public`。

Good：只有 `api` 层 public，其余 `internal`。可见性是编译期约束，比文档约定可靠得多。

### 一个 feature 的资源散落全局

Bad：`app/src/main/res/values/strings.xml` 里堆着所有 feature 的文案。

Good：feature 私有文案放在 feature 模块 `res` 内，带 `resourcePrefix`。

## 包 → 模块演进 / Package to Module Migration

因为包结构与模块结构同构，提升成本被压到最低。

触发条件（满足任一即可评估）：

- feature 代码量或编译耗时显著影响迭代。
- 多人并行开发同一功能域，需要独立编译与测试边界。
- 需要按需交付、动态特性或独立发布。
- 该 feature 已被其他 feature 引用，需要用 `internal` 做编译期隔离。

迁移步骤：

1. 静态检查该 feature 包内是否存在对其他 feature 内部符号的 import，先清零。
2. 把对外必需符号收敛到 `api` 子包，其余标记 `internal`。
3. 创建 `:feature:x:api` 与 `:feature:x:impl` 两个 Gradle 模块。
4. **整体移动目录，保持包名不变**，避免大规模 import 改写。
5. 在 `:app` 完成 DI 绑定与 NavHost 注册，运行单元测试与 assemble 验证。
6. 更新 `module-map.md` 的模块表、允许依赖与禁止依赖。

## 自动化校验 / Automated Enforcement

分包规则必须由工具兜底，不能只依赖 review。以下为示例，按项目实际技术栈选用并记录到 `project-rules.md`。

Konsist（Kotlin 架构测试）：

```kotlin
@Test
fun `feature packages must not depend on other feature packages`() {
    Konsist.scopeFromProject()
        .files
        .filter { it.packagee?.name?.startsWith("com.example.feature.") == true }
        .assertFalse { file ->
            val currentFeature = file.packagee?.name?.split(".")?.getOrNull(3)
            file.imports.any {
                it.name.startsWith("com.example.feature.") &&
                    it.name.split(".").getOrNull(3) != currentFeature &&
                    !it.name.contains(".api.")
            }
        }
}
```

Gradle 依赖方向校验（示例思路）：

```kotlin
// 在 convention plugin 中校验：impl 模块不得依赖其他 impl 模块
configurations.matching { it.name == "implementation" }.configureEach {
    dependencies.withType<ProjectDependency>().configureEach {
        val target = dependencyProject.path
        require(!(project.path.endsWith(":impl") && target.endsWith(":impl"))) {
            "Forbidden dependency: ${project.path} -> $target"
        }
    }
}
```

其他可选手段：

- `resourcePrefix` 强制资源命名边界。
- Android Lint 自定义规则拦截跨 feature import。
- 模块依赖图快照测试，依赖关系变化必须显式更新基线。

## AI 执行契约 / AI Execution Contract

AI 在本项目生成或修改代码时，必须遵守以下流程，用于保证代码内聚性。

开始编码前：

1. 明确本次改动的 **feature root**，并在计划中写出该路径。
2. 读取该 feature 现有目录结构，沿用既有分包与命名，不引入新的组织方式。
3. 若任务需要触碰多个 feature，先停止并说明原因，请求确认。

编码时：

4. 每个新建文件必须走完"新建文件决策树"。
5. 每个新建类型显式标注可见性，默认 `internal`。
6. 不得在 `:core:*` 中创建带 feature 名的类型。
7. 不得为了"以后可能复用"提前下沉代码。
8. 新增 `public` 符号、新增跨 feature 依赖、新增 `:core:*` 文件，三者中任一出现时必须停止并请求确认。

输出时，在最终回复中附加分包影响说明：

```md
Feature root: {path}

New / moved files:
- {path} | layer={api|ui|domain|data|navigation|di} | visibility={public|internal|private}

Cross-feature impact: none | {说明依赖方式与理由}
Public surface change: none | {新增符号 + 理由}
Sink to core: none | {目标模块 + 调用方数量}
module-map.md update: not required | required（{需要更新的行}）
```

若上述任一项为非 `none`，必须在 `module-map.md` 中同步登记后才算完成。
