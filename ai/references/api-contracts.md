# API Contracts Template

本文件用于防止 AI 凭空创造 API shape、database schema、SDK methods、analytics events 和 deep links。

## HTTP APIs

| Feature | Method | Path | Request model | Response model | Source of truth |
| --- | --- | --- | --- | --- | --- |
| `{feature}` | `{GET/POST}` | `{path}` | `{request_dto}` | `{response_dto}` | `{openapi_or_retrofit_file}` |

Rules:

- 不要创建 source of truth 中不存在的 request/response fields。
- 不要在没有显式 mapper 的情况下重命名 server fields。
- 不要修改 error handling，除非同步更新 error contract。

## Database

| Entity | DAO | Migration owner | Source of truth |
| --- | --- | --- | --- |
| `{entity}` | `{dao}` | `{owner}` | `{schema_path}` |

Rules:

- Schema changes require migrations。
- 项目支持时，migration behavior 必须有测试覆盖。

## SDKs

| SDK | Wrapper | Allowed call sites | Notes |
| --- | --- | --- | --- |
| `{sdk_name}` | `{wrapper_class}` | `{modules}` | `{notes}` |

Rules:

- 使用 wrapper 或 facade，不要从 UI 直接调用 vendor SDK。
- 测试中使用 fake/mock SDK wrapper。

## Analytics

| Event | Trigger | Required properties | Source |
| --- | --- | --- | --- |
| `{event_name}` | `{trigger}` | `{properties}` | `{tracking_doc}` |

Rules:

- Do not invent event names or properties。
- 不要上报 private data。

## Deep Links and Routes

| Route | Owner | Parameters | Source |
| --- | --- | --- | --- |
| `{route}` | `{owner}` | `{params}` | `{navigation_file}` |

Rules:

- 不要新增 route parameters，除非同步更新 navigation tests 和文档。

