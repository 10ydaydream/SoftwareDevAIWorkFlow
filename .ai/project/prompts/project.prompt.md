# Project Prompt - Copy-Ready Android Project Overlay

本文件可以随 `.ai/` 直接复制到任意 Android 项目中使用。复制后即使尚未完成项目特化，也可以作为 AI 任务入口；未知信息必须通过读取仓库事实确认，不能凭空补全。

Use this file as the project-level prompt overlay. Keep stable technical identifiers in English, and describe business context / decisions in Chinese when that is clearer for the team.

## Project Overlay

复制到真实项目后，优先补充本节。暂时未知的项目事实保留 `TBD`，并要求 AI 在任务开始前从仓库中确认。

- Project name: `TBD`
- Repository path: `TBD`
- Product / business context: `TBD`
- Main package namespace: `TBD`
- Minimum supported API: `TBD`
- Primary UI stack: `TBD` (`Compose` / `View` / mixed)
- Architecture style: `auto-detected (MVVM|MVI)`（首次任务前运行 `.ai/scripts/detect_arch.py` 或读取仓库，落档为 `detected:MVVM`/`detected:MVI`；绿地默认 MVI）
- Dependency management: `TBD` (`libs.versions.toml` / buildSrc / convention plugins / other)
- Verification commands:
  - Unit tests: `TBD`
  - Lint: `TBD`
  - Assemble: `TBD`
- Important entry points:
  - App entry: `TBD`
  - Navigation graph / routes: `TBD`
  - DI entry: `TBD`
- Project-specific hard constraints:
  - `TBD`

## Context Loading Order

每次开始项目任务前，AI 必须按顺序读取：

1. `AGENTS.md`
2. `.ai/rules/common-rules.md`
3. `.ai/project/rules/project-rules.md`
4. `.ai/project/references/module-map.md`
5. `.ai/project/references/architecture.md`
6. `.ai/project/references/package-structure.md`（涉及新建文件、分包、模块边界、可见性时）
7. `.ai/project/references/api-contracts.md`（涉及接口、数据库、SDK、埋点、Deep Link 时）
8. `.ai/project/references/conventions.md`
9. 目标模块的 `build.gradle(.kts)`、源码、测试和相邻实现

如果上述文件不存在或仍是模板状态，先根据仓库事实生成“待确认项目事实清单”，再继续实现。

若 `.ai/project/rules/project-rules.md` 的 `Architecture style` 仍是 `TBD`/未落档，进入实现前先运行 `.ai/scripts/detect_arch.py` 检测（或人工读取仓库源码信号），把结果落档为 `detected:MVVM` / `detected:MVI`；绿地项目默认 MVI。已落档范式切换必须先与用户确认（详见 `architecture.md` 的 Architecture Auto-Detection）。

## Default Task Prompt

将下面模板作为大多数 Android 开发任务的起点。可以删除无关字段，但不要删除验收标准和验证要求。

```md
Task:
{用 1-3 句话描述需求、bug、重构或测试目标}

Business context:
{用户场景、业务目标、为什么要做；未知则写 TBD}

Target scope:
- Module(s): {Gradle modules / package / feature}
- Entry point(s): {Activity / Fragment / Composable route / public API / service}
- Related files:
  - UI: {paths or TBD}
  - State holder: {ViewModel / Presenter paths or TBD}
  - Domain / UseCase: {paths or TBD}
  - Data / Repository / SDK: {paths or TBD}
  - Navigation / Deep link: {paths or TBD}
  - Tests: {paths or TBD}

Acceptance criteria:
- {可观察行为 1}
- {可观察行为 2}
- {边界情况 / 错误态 / 兼容性要求}

Constraints:
- Follow `common-rules.md` and `project-rules.md`.
- Do not invent APIs, routes, analytics events, resource names, modules, or business rules.
- Reuse existing components, helpers, state models, repositories, fakes, and test patterns first.
- If project facts change, update `.ai/references/*`.

Verification:
- Run or explain: {test/lint/assemble command}
- If unable to run, explain the blocker and provide manual verification steps.
```

## Feature Development Prompt

```md
Implement feature: {feature name}

Before coding:
1. Inspect module ownership in `.ai/project/references/module-map.md`.
2. Declare the target feature root path. All new files must land inside it.
3. Locate existing UI/state/data patterns in the target feature or nearest similar feature.
4. Propose a short plan with files to touch (path + layer + visibility), dependency direction, and test strategy.

Implementation preference:
- Follow Package By Feature: one feature root, layers inside it, `internal` by default.
- UI renders immutable state and emits events.
- ViewModel / Presenter coordinates state, side effects, and use cases.
- Repository hides data source details.
- Add or update tests for business logic, state transitions, and regressions.

Stop and confirm before:
- Adding a public symbol to the feature `api` layer.
- Adding any cross-feature dependency.
- Creating or modifying a file under `:core:*`.
```

## Bugfix Prompt

```md
Fix bug: {bug description}

Required flow:
1. Reproduce or infer the failing path from code, tests, logs, or user steps.
2. Identify root cause before editing.
3. Make the smallest change that fixes the observed behavior without broad refactor.
4. Add regression test when the project has a suitable test seam.
5. Report changed files, verification, and remaining risk.
```

## Review Prompt

```md
Review this change as an Android code reviewer.

Focus on:
- Behavioral regressions
- Module boundary violations
- Lifecycle / coroutine / threading issues
- Compose state and side-effect correctness
- Resource, permission, privacy, and security risks
- Missing tests or weak verification

Return findings first, ordered by severity, with file and line references.
```

## Project Knowledge Update Rule

当任务中确认了新的项目事实，例如模块职责、导航路由、公共 API、埋点事件、依赖策略、构建命令、架构约束，AI 必须同步更新：

- `.ai/project/rules/project-rules.md`: hard rules and project-specific constraints
- `.ai/project/references/module-map.md`: module ownership, dependency direction, public surface registry, cross-feature dependency log, sink log
- `.ai/project/references/architecture.md`: architecture decisions and rationale
- `.ai/project/references/package-structure.md`: packaging strategy, feature layout, visibility policy
- `.ai/project/references/api-contracts.md`: API / DB / SDK / analytics / deep link contracts
- `.ai/project/references/conventions.md`: naming, resources, testing, code style conventions

