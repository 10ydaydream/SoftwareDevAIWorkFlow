# Project-Specific Android Prompt Template

每个 Android 项目接入时填充以下占位符。业务上下文建议中文描述，技术对象保留真实英文类名、模块名、route、event name。

```md
Project:
{project_name}

Business context:
{business_context}

Target module:
{module_name}

Entry points:
- {entry_point_1}
- {entry_point_2}

Related files:
- UI components: {ui_paths}
- ViewModel / Presenter: {state_holder_paths}
- Domain / UseCase: {domain_paths}
- Repository / DataSource: {data_paths}
- Navigation: {navigation_paths}
- Analytics: {analytics_paths}
- Error handling: {error_handling_paths}
- Tests: {test_paths}

API or SDK contracts:
- {api_contract_paths}

Acceptance criteria:
- {acceptance_1}
- {acceptance_2}
- {acceptance_3}

Project constraints:
- Login route: {login_route}
- Error mapper: {error_mapper}
- Analytics facade: {analytics_facade}
- Design system package: {design_system_package}
- Minimum supported API: {min_sdk}

Instructions:
1. 修改前先阅读 AGENTS.md 和 project rules。
2. 在 .ai/references/module-map.md 中确认 module ownership 和 allowed dependencies。
3. 优先复用 existing UI components、state models、repositories、test fakes。
4. 除非已有 shared abstraction，否则改动限制在 target feature 内。
5. 如果本任务改变项目事实，更新 references。
```

## Prompt Variables

- `{project_name}`: App 或仓库名。
- `{business_context}`: 业务背景和用户如何感知该变化。
- `{module_name}`: Gradle module 或 feature module。
- `{entry_points}`: Activity、Fragment、Compose route、navigation destination 或 public API。
- `{api_contract_paths}`: OpenAPI、Retrofit interface、DTO、SDK docs 或 database schema 文件。
- `{acceptance_*}`: 可观察行为，不写成实现愿望。
- `{project constraints}`: 真实项目对象，AI 不得凭空创造。

