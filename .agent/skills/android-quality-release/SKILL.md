---
name: android-quality-release
description: Use when changing Android performance, security, privacy, build configuration, lint/static analysis, CI, release packaging, signing, or production readiness.
role: release
---

# Android Quality and Release / Android 质量与发布

Use this skill for Android performance, security, privacy, build configuration, lint/static analysis, CI, release packaging, signing, and production readiness.
当任务涉及 Android 性能、安全、隐私、构建配置、lint/静态分析、CI、发布包、签名和生产就绪性时使用本 skill。

Always follow `AGENTS.md` first.
始终优先遵循 `AGENTS.md`。

## Performance / 性能

- Avoid main-thread blocking, ANR risk, long startup work, overdraw, and deep layout nesting. / 避免主线程阻塞、ANR 风险、启动耗时、过度绘制和深层布局嵌套。
- Avoid long-running work in `Application`, Activity startup, or Composable composition. / 避免在 `Application`、Activity 启动或 Composable 组合阶段执行耗时任务。
- Use paging, lazy loading, and existing image loading/caching libraries for large or media-heavy data. / 大数据或重媒体场景使用分页、懒加载和现有图片加载/缓存库。
- Consider Baseline Profiles, App Startup, and Splash Screen API only when the project already uses them or the task targets startup performance. / 仅在项目已有或任务针对启动性能时考虑 Baseline Profiles、App Startup 和 Splash Screen API。
- For memory leaks, inspect lifecycle ownership and use project-approved leak detection if available. / 内存泄漏场景检查生命周期归属，并使用项目认可的泄漏检测工具。

## Security and Privacy / 安全与隐私

- Never log secrets, tokens, passwords, private keys, precise location, private identifiers, or sensitive request/response bodies. / 不记录 secret、token、密码、私钥、精确位置、私有标识符或敏感请求响应正文。
- Use Android Keystore or project-approved secure storage for sensitive data. / 敏感数据使用 Android Keystore 或项目认可的安全存储。
- Preserve existing Network Security Config unless the task explicitly changes it. / 除非任务明确要求，不修改现有 Network Security Config。
- Treat certificate pinning, anti-tamper, obfuscation, and debug restrictions as product/security decisions requiring project confirmation. / 将证书锁定、防篡改、混淆和调试限制视为需要项目确认的产品/安全决策。
- Keep signing keys and secrets out of source code, resources, screenshots, and test fixtures. / 签名密钥和 secrets 不进入源码、资源、截图和测试夹具。

## Build and Dependencies / 构建与依赖

- Use Gradle Kotlin DSL or the existing build script style. / 使用 Gradle Kotlin DSL 或项目现有构建脚本风格。
- Use Gradle Version Catalogs or the existing dependency management mechanism. / 使用 Gradle Version Catalogs 或项目现有依赖管理机制。
- Do not add dependencies unless necessary and approved by `AGENTS.md` constraints. / 除非必要且满足 `AGENTS.md` 约束，不新增依赖。
- Keep debug, release, staging, flavors, signing, and ProGuard/R8 behavior compatible with existing configuration. / 保持 debug、release、staging、flavor、签名和 ProGuard/R8 行为与现有配置兼容。
- Do not change package name, application id, minSdk, targetSdk, signing, or publishing config without explicit request. / 未明确要求，不修改包名、application id、minSdk、targetSdk、签名或发布配置。

## Code Quality / 代码质量

- Prefer existing lint, Detekt, ktlint, ktfmt, or IDE formatting rules. / 优先使用现有 lint、Detekt、ktlint、ktfmt 或 IDE 格式化规则。
- Do not run broad formatting that creates unrelated churn. / 不执行产生无关噪音的大范围格式化。
- Remove unused imports only in files touched by the task. / 只在本次任务触及文件中移除未使用 import。
- Keep comments focused on non-obvious logic. / 注释只解释不明显逻辑。

## Release Readiness / 发布就绪

- Use Android App Bundle, APK, signing, Play Console, staged rollout, or A/B testing guidance only when relevant to the task and project flow. / 仅在任务和项目流程相关时使用 AAB、APK、签名、Play Console、灰度发布或 A/B 测试建议。
- For release-impacting changes, document behavior impact, rollback considerations, and verification commands. / 对影响发布的变更记录行为影响、回滚考虑和验证命令。
- For UI-significant changes, provide screenshots or manual verification notes when possible. / UI 重大变化尽量提供截图或手动验证说明。

## Obfuscation / 混淆安全

混淆属于产品/安全决策，改动须遵守 `.ai/references/obfuscation.md` 与 `common-rules.md` 的混淆安全硬约束：

- 构建配置改动保持 ProGuard/R8 行为兼容；新增 `-keep` 规则统一加到对应模块的 `proguard-rules.pro` / `consumer-rules.pro`，与 `project-rules.md` 协调，避免多处重复。 / Keep rules go to module proguard files, coordinated with project-rules.md.
- 发布前必须在 `minifyEnabled true` 的 release 构建（`assembleRelease` / `bundleRelease`）下验证关键路径；重点排查 `ClassNotFoundException`、`NoSuchMethodException`、`JsonDataException`、`UnsatisfiedLinkError`、资源 `NotFoundException`。 / Verify release build with obfuscation enabled.
- R8 full mode（`android.enableR8.fullMode=true`）下约束更严，凡依赖推断保留的项都要显式 `-keep`。 / Full mode needs explicit keep rules.
- 若无法本地跑 release 构建，必须在回复中明确提示用户在开启混淆的包上验证，并列出高风险场景（序列化、反射、DI、manifest 组件、JNI、WebView、动态资源）。 / If release build cannot run, explicitly warn the user.

## Verification / 验证

- Run focused Gradle tasks first, then broader checks when risk is high. / 先运行聚焦 Gradle 任务，高风险时再运行更广泛检查。
- Typical checks include unit tests, lint, assemble, connected tests, and release build tasks depending on scope. / 常见检查包括单元测试、lint、assemble、connected tests 和 release 构建任务，按范围选择。
- If verification cannot run, state why and list residual risk. / 无法运行验证时说明原因并列出剩余风险。

