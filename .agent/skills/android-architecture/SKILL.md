---
name: android-architecture
description: Use when designing, reviewing, or changing Android app architecture, module boundaries, package/resource conventions, ViewModel/state holder design, MVVM/MVI/Clean Architecture layering, dependency direction, or cross-layer contracts.
role: architecture
---

# Android 架构



## 需要阅读的上下文
- 架构说明
- 分包规范（PBF）
- 模块边界
- 项目特定规则
- 目标模块构建文件和现有依赖
- 附近源码和测试
## 架构默认规则
- 优先遵循项目现有架构。
- 默认采用 MVVM + 单向数据流 + Repository；仅在复杂度需要时引入 Domain/UseCase 和 Clean Architecture。
- 常见 Android 分层为 UI、ViewModel/StateHolder、可选 Domain/UseCase、Repository、DataSource/API/DB/SDK。
- 一致使用 MVVM、MVI 风格 State/Event/Effect、Clean Architecture 或项目既有模式。
- UI 代码只负责渲染状态和发出事件。
- 业务规则放在状态持有者、用例、领域服务或项目等价层。
- 通过 Repository 或项目认可抽象隐藏数据源细节。
- DTO、Entity、SDK 对象和 Domain Model 结构不同时使用显式 mapper。
- 显式建模 loading、empty、error、content 状态。
- 将导航、snackbar、权限弹窗和外部 intent 视为一次性 effect。
## 模块规则
- 遵循 `.ai/references/module-map.md` 中记录的依赖方向。
- 除非架构、归属和构建影响清晰，不新增模块。
- 除非明确记录，不新增跨 feature 依赖。
- 只有至少两个真实调用方存在，或平台边界要求时，才移动共享代码。
- 不向 UI 或 domain 层暴露数据层实现类型。
- `:core:*` 不依赖 feature。
- feature 模块只承载本功能 UI、状态持有者、导航入口和私有组件。
## 分包与资源规则

- 顶层按业务功能切分，层次结构存在于 feature 内部。
- 禁止在根包创建 `ui/`、`viewmodel/`、`model/`、`repository/` 等 layer-first 顶层目录。
- 一个 feature 的 UI、状态持有者、domain、data、navigation、DI 全部收敛在同一个 feature root。
- feature 内的 `domain/` 和 `data/` 是该 feature 私有的，不是全局层。
- 每个屏幕作为自包含目录组织：`Route`、`Screen`、`ViewModel`、`Contract`、`component/`。
- feature 内类型默认 `internal`，只有 `api` 层可以是 `public`。
- Public surface 只允许 route、entry point、能力接口和跨 feature 最小 model；`api` 层不得出现 DTO、Entity、Retrofit、Room、SDK 类型。
- Keep reusable design-system components, theme, icons, typography, spacing, and shared UI tokens in `core:designsystem` / `core:ui` or the project equivalent. / 将复用设计系统组件、主题、图标、字体、间距和共享 UI token 放在 `core:designsystem` / `core:ui` 或项目等价模块。
- feature 私有资源和组件留在 feature 模块内。
- 避免硬编码用户可见文案、颜色、尺寸和路由常量。
- 每个 feature 的资源必须带 feature 前缀，如 `home_title`、`profile_avatar_desc`；模块化后用 `resourcePrefix` 强制。
- 避免无职责的垃圾桶包名：`utils`、`common`、`helper`、`base`、`misc`、`manager`。
## 功能解耦规则
- feature 之间禁止依赖实现，`:feature:a:impl` 只能依赖 `:feature:b:api`。
- 跨 feature 通信只允许四种：route 契约、`api` 能力接口 + DI、下沉到 `:core:*`、应用级事件。
- `:app` 是唯一同时可见所有实现的模块，只做 DI 与导航装配，不写业务规则。
- 不得在 `:core:*` 中放带 feature 名的类型，这是伪解耦，必须退回 feature `api`。
- 共享下沉遵循 Rule of Three：1 个调用方保留，2 个可选并说明理由，3 个及以上下沉并记录到 `module-map.md`。
- 验收判据：删除一个功能应等于删除一个目录加移除一处注册。
## 新建文件放置
新建任何文件前按顺序回答。
1. 它属于哪个 feature root？
2. Which layer inside that feature? `api` / `ui/{screen}` / `domain` / `data` / `navigation` / `di`. / 在 feature 内属于哪一层？
3. 可见性是什么？默认 `internal`。
4. 是否需要跨 feature 访问？如果需要，先停止并请求确认。
5. 是否已有 2 个以上真实调用方支撑下沉？没有就留在 feature 内。
## 状态持有者规则
- ViewModel/Presenter 协调 UI 状态、用户事件、用例和一次性效果。
- 使用项目模式暴露可观察状态，如 `StateFlow`、`LiveData` 或等价方案。
- ViewModel 不持有 `Activity`、`Fragment`、`View` 或 `Composable` 引用。
- 避免在 ViewModel 中直接使用 `Context`，除非项目已有认可的应用级抽象。
## 停止条件


- New public API / 新 public API
- 新模块或跨模块依赖
- feature `api` 层新增 public 符号
- 新增跨 feature 依赖
- 把代码下沉到 `:core:*`
- 影响全项目的新分包或资源规范
- 数据库 schema 变化
- 网络或 API 契约变化
- 导航路由或 deep link 契约变化
- DI 框架变化
