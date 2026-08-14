---
type: reference
category: ai-workflow
status: template
tags:
  - ai-workflow
  - android
  - class-map
  - reference
---

# Key Classes / 关键类地图

本文件是 `module-map.md` 的**类粒度补充**，承接"模块对应关系"之下的"关键类说明"沉淀。
模块层解决"东西在哪一层"，本文件解决"哪个类负责什么、怎么用、何时别用"。

## 加载方式（重要）

- **按需加载**：`AGENTS.md` 仅保留本文件的索引要点，不把整文件塞入每个会话的上下文。
- 只在任务涉及对应模块 / 类时才读取本文件；若接入 Open WebUI RAG，则按命中块召回，而非全量注入。
- 这既是速度约束，也是 token 约束：文件保持精简，才能长期**净省 token**（见下方"范围规则"）。膨胀后每个会话都白读一大坨，会翻转成净亏。

## 范围规则（Scope）

- **只记**：对外 public 符号对应的类、跨 feature / 跨层协作的关键类、易被误用或职责不直观的类。
- **不记**：feature 内部 private / internal 类、纯样板类、命名已自解释的类。
- 与 `module-map.md` 的 Public Surface Registry 互补：那里登记"暴露了什么"，这里登记"它是什么、怎么用、何时别用"。

## 记录纪律（Discipline）

- 新增 public-surface 类，或某类职责发生偏移时，必须同步更新本文件。
- 每条记录带 `last verified` 日期；超过 90 天未验证视为待复核，重构前优先核对。
- 重构 / 改名 / 移动类后必须同步更新，避免过期上下文（见 `module-map.md` 顶部"保持实时更新"）。
- 记录内容只写**非显然**信息（职责、关键协作者、何时用 / 何时别用、坑），不复述签名或命名已自解释的内容，避免与代码本身重复成两个真相源。

## Key Classes Table

| Class | Module / Feature | Responsibility (1 行) | Key collaborators | Use when / Avoid when | Gotchas | Last verified |
| --- | --- | --- | --- | --- | --- | --- |
| `{ClassName}` | `:feature:{name}:api` | `{一句话职责}` | `{协作者类}` | `{何时用} / {何时别用}` | `{坑 / 约束}` | `{YYYY-MM-DD}` |

## 填写示例（落地后保留 1-2 条真实记录即可，删去占位）

| Class | Module / Feature | Responsibility (1 行) | Key collaborators | Use when / Avoid when | Gotchas | Last verified |
| --- | --- | --- | --- | --- | --- | --- |
| `LoginRoute` | `:feature:auth:api` | 登录流程的跨 feature 路由契约与入口 | `:app` NavHost、`AuthViewModel` | 其他 feature 跳转登录时 / 不要直接持有 Activity | route 必须登记到 Public Surface Registry | 2026-08-14 |
