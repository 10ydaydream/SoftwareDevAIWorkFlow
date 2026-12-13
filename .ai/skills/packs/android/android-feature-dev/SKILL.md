---
name: android-feature-dev
description: Use when implementing a new Android feature or expanding an existing feature across UI, state holder, domain, data, and tests.
role: dev
---
# Android 功能开发



## 工作流
1. 阅读 `AGENTS.md`、`.ai/rules/`、`.ai/project/references/package-structure.md`、其他相关 references、目标源码和既有测试。
1.5 **先确认架构范式**：读取 `.ai/project/rules/project-rules.md` 的 `Architecture style`；若为 `TBD`/未落档，运行 `.ai/scripts/detect_arch.py` 或扫描源码信号，落档 `detected:MVI`/`detected:MVVM`（绿地默认 MVI）。后续文件生成按对应契约。
2. 确认目标模块、归属、入口、导航路由、现有组件和测试模式。
3. **编码前先声明 feature root 路径**，所有新文件必须落在其中。
4. 复述验收标准并列出未知点。
5. 规划能交付可用行为的最小垂直切片，并列出目标文件路径、所属层和可见性。
6. 只实现任务需要的层：UI State、User Events、ViewModel/Presenter、Domain/UseCase、Repository/DataSource、Navigation、Tests。
7. 运行相关验证命令。
8. 项目事实变化时更新 references。
## Android 默认规则
- 优先使用 Kotlin 和项目现有模式。
- 使用单向数据流：状态向下，事件向上。
- 业务规则不放在 UI 代码中。
- 使用生命周期感知的 coroutine 和 Flow API。
- 复用现有 DI、导航、设计系统、错误映射、埋点和依赖管理。
## 分包默认规则

- 所有新文件放进同一个 feature root，不要把一个功能散布到 layer-first 顶层目录。
- 每个屏幕组织为 `ui/{screen}/`，包含 `Route`、`Screen`、`ViewModel`、`Contract`(+`Processor`) 和 `component/`。MVI 屏把 `Contract` 拆为 `Intent`/`State`/`Effect` + `Processor`；MVVM 屏用 `StateFlow`/`LiveData` + `onEvent`（详见 `architecture.md` 的 MVI Contract Skeleton）。
- 除非属于 feature `api` 层，否则新类型一律 `internal`。
- feature 私有的 model、DTO、DAO、mapper 留在 feature 内，不放进 `:core:*`。
- 不为单一调用方创建共享 helper。
- 新增 public 符号、跨 feature 依赖或 `:core:*` 文件前，先停止并确认。

## 相关 Skills
- 模块边界、分层职责、状态持有者设计和 public contract 使用 `android-architecture`。
- Compose、View、生命周期、导航、权限、资源、无障碍和国际化使用 `android-ui-platform`。
- Repository、Room/DataStore、Retrofit/Ktor、缓存、同步和错误映射使用 `android-data-network`。
- 性能、安全、隐私、构建配置、lint、CI 和发布就绪使用 `android-quality-release`。

## 检查项
- 涉及异步数据时，UI 覆盖 loading、empty、error、success 状态。
- 事件明确且可测试。
- Domain/Data 模型结构不一致时使用显式 mapping。
- 模块依赖遵循 `.ai/project/references/module-map.md`。
- 所有新文件位于同一 feature root，层次和可见性正确。
- 未经确认没有新增 public 符号、跨 feature 依赖或 `:core:*` 文件。
- 删除该功能仍等于删除一个目录加移除一处注册。
- 不编造 API 字段、路由、埋点事件、资源或模块归属。
- 行为变化有测试或明确验证说明。

## 输出

同时附上分包影响说明。

```md
Feature root: {path}

New / moved files:
- {path} | layer={api|ui|domain|data|navigation|di} | visibility={public|internal|private}

Cross-feature impact: none | {说明依赖方式与理由}
Public surface change: none | {新增符号 + 理由}
Sink to core: none | {目标模块 + 调用方数量}
module-map.md update: not required | required（{需要更新的行}）
```
