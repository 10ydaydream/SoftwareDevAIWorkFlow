---
name: android-ui-platform
description: Use when changing Android UI, Jetpack Compose, traditional View system, lifecycle behavior, navigation, permissions, accessibility, or resources.
role: dev
---

# Android UI and Platform / Android UI 与平台能力

Use this skill for Android UI work, Jetpack Compose, traditional View system, lifecycle behavior, navigation, permissions, resources, accessibility, and internationalization.
当任务涉及 Android UI、Jetpack Compose、传统 View、生命周期、导航、权限、资源、无障碍和国际化时使用本 skill。

Always follow `AGENTS.md` first.
始终优先遵循 `AGENTS.md`。

## UI Architecture / UI 架构

- Follow Unidirectional Data Flow: state down, events up. / 遵循单向数据流：状态向下，事件向上。
- UI renders immutable state and emits typed events. / UI 渲染不可变状态并发出类型化事件。
- Keep business rules out of Composables, Activities, Fragments, and custom Views. / 业务规则不放在 Composable、Activity、Fragment 或自定义 View 中。
- Model one-time effects explicitly for navigation, snackbar, permission prompt, and external intent. / 对导航、snackbar、权限请求、外部 intent 等一次性效果建模。

## Jetpack Compose / Jetpack Compose

- Prefer Compose for new UI when the project already uses Compose. / 项目已使用 Compose 时，新 UI 优先使用 Compose。
- Use reusable `@Composable` functions with clear parameters and stable state. / 使用参数清晰、状态稳定的可复用 `@Composable`。
- Use `remember`, `derivedStateOf`, `LaunchedEffect`, and `DisposableEffect` intentionally. / 有意识地使用 `remember`、`derivedStateOf`、`LaunchedEffect` 和 `DisposableEffect`。
- Collect flows with lifecycle-aware APIs such as `collectAsStateWithLifecycle`. / 使用 `collectAsStateWithLifecycle` 等生命周期感知 API 收集 Flow。
- Provide loading, empty, error, and success states for async screens. / 异步页面提供 loading、empty、error、success 状态。
- Avoid unnecessary recomposition and expensive work during composition. / 避免不必要重组和组合阶段的昂贵计算。

## Traditional View System / 传统 View 系统

- Prefer View Binding over `findViewById` when the project supports it. / 项目支持时优先使用 View Binding 替代 `findViewById`。
- Do not introduce Data Binding unless the project already uses it and the task benefits from it. / 除非项目已有且任务确有收益，不新增 Data Binding。
- Use `viewLifecycleOwner` for Fragment observation. / Fragment 中观察数据使用 `viewLifecycleOwner`。
- For custom Views, respect measure, layout, draw, and invalidation rules. / 自定义 View 遵循测量、布局、绘制和刷新规则。
- Use `RecyclerView` ViewHolder patterns correctly for large or reusable lists. / 大列表或复用列表正确使用 `RecyclerView` ViewHolder 模式。

## Navigation and Permissions / 导航与权限

- Use the project's existing navigation system. / 使用项目已有导航系统。
- Treat routes, Safe Args, deep links, and external intents as contracts. / 将路由、Safe Args、deep link 和外部 intent 视为契约。
- Check runtime permissions for camera, media, location, notifications, Bluetooth, and other protected APIs. / 对相机、媒体、位置、通知、蓝牙等受保护 API 检查运行时权限。
- Consider configuration changes and process death for user-facing state. / 面向用户的状态需考虑配置变更和进程死亡。

## Resources, Accessibility, and I18n / 资源、无障碍与国际化

- Put user-facing text in string resources unless the project uses another localization system. / 面向用户文本放入字符串资源，除非项目使用其他本地化系统。
- Use existing themes, colors, dimensions, typography, and design system components. / 复用现有主题、颜色、尺寸、字体和设计系统组件。
- Add meaningful `contentDescription` for non-decorative icons and images. / 为非装饰性图标和图片添加有意义的 `contentDescription`。
- Support dark theme, font scaling, screen size adaptation, and RTL where relevant. / 相关时支持深色主题、字体缩放、屏幕适配和 RTL。
- Use `WindowInsets` or the project wrapper for status and navigation bars. / 使用 `WindowInsets` 或项目封装处理状态栏和导航栏。

## Verification / 验证

- Prefer ViewModel/state tests for state transitions. / 状态变化优先使用 ViewModel/state 测试。
- Use Compose UI tests, screenshots, previews, or documented manual verification for UI behavior when available. / 可用时使用 Compose UI 测试、截图、Preview 或明确手动验证。
- Device/emulator verification is important for permissions, navigation, lifecycle, and platform APIs. / 权限、导航、生命周期和平台 API 需要重视设备或模拟器验证。

