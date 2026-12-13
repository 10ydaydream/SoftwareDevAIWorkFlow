---
name: android-ui-platform
description: Use when changing Android UI, Jetpack Compose, traditional View system, lifecycle behavior, navigation, permissions, accessibility, or resources.
role: dev
---
# Android UI 与平台能力
当任务涉及 Android UI、Jetpack Compose、传统 View、生命周期、导航、权限、资源、无障碍和国际化时使用本 skill。
始终优先遵循 `AGENTS.md`。
- 进入 UI 任务前，按 `.ai/project/rules/project-rules.md` 的 `Architecture style` 选择状态收集方式：MVI 用 `store.collectState()`/`collectEffect()` + `dispatch(intent)`；MVVM 用 `collectAsStateWithLifecycle(uiState)` + `onEvent(...)`。
- 遵循单向数据流：状态向下，事件向上。
- UI 渲染不可变状态并发出类型化事件。
- 业务规则不放在 Composable、Activity、Fragment 或自定义 View 中。
- 对导航、snackbar、权限请求、外部 intent 等一次性效果建模。
- 项目已使用 Compose 时，新 UI 优先使用 Compose。
- 使用参数清晰、状态稳定的可复用 `@Composable`。
- 有意识地使用 `remember`、`derivedStateOf`、`LaunchedEffect` 和 `DisposableEffect`。
- 使用 `collectAsStateWithLifecycle` 等生命周期感知 API 收集 Flow。
- 异步页面提供 loading、empty、error、success 状态。
- 避免不必要重组和组合阶段的昂贵计算。
## 传统 View 系统
- 项目支持时优先使用 View Binding 替代 `findViewById`。
- 除非项目已有且任务确有收益，不新增 Data Binding。
- Fragment 中观察数据使用 `viewLifecycleOwner`。
- 自定义 View 遵循测量、布局、绘制和刷新规则。
- 大列表或复用列表正确使用 `RecyclerView` ViewHolder 模式。
## 导航与权限
- 使用项目已有导航系统。
- 将路由、Safe Args、deep link 和外部 intent 视为契约。
- 对相机、媒体、位置、通知、蓝牙等受保护 API 检查运行时权限。
- 面向用户的状态需考虑配置变更和进程死亡。
## 资源、无障碍与国际化
- 面向用户文本放入字符串资源，除非项目使用其他本地化系统。
- 复用现有主题、颜色、尺寸、字体和设计系统组件。
- 为非装饰性图标和图片添加有意义的 `contentDescription`。
- 相关时支持深色主题、字体缩放、屏幕适配和 RTL。
- 使用 `WindowInsets` 或项目封装处理状态栏和导航栏。
- 状态变化优先使用 ViewModel/state 测试。
- 可用时使用 Compose UI 测试、截图、Preview 或明确手动验证。

