---
name: api-contract-first
description: Use when a task spans two or more stacks (for example Android client plus web backend plus frontend) or changes an API, schema, event, or deep-link contract. Locks the contract before either side implements, enforces two-phase commits and contract tests, and prevents silent drift between consumers and providers.
role: architecture
---

# 跨栈契约先行（通用）

适用任意多栈组合：客户端 + 后端、后端 + Web 前端、多个服务之间。内核技能，不绑定具体语言或框架。

## 何时使用

- 一个任务同时改到 `stacks` 中声明的 ≥2 个栈（如 Android 改请求模型 + 后端改接口 + Web 改调用）。
- 变更 HTTP/ RPC / 消息事件 / 数据库 schema / SDK 方法签名 / 埋点事件 / 深链路由中的任何一个**对外契约**。
- 任一端声称"另一端应该已经按新字段改了"——这正是契约漂移的典型起点。

单栈内部的小改动不需要本技能；按 Task Router 正常分流即可。

## 工作流

0. **声明 scope**：先读 `.ai/project/project-profile.yml`，列出本任务涉及的栈 `scope: [android, backend, web]`。若涉及未声明的栈，**停止并上报人类**改画像（同时更新 `last_verified`），不要临时跨界。
1. **契约先行**：动手前先定位/创建契约工件。已有项目事实见 `.ai/project/references/api-contracts.md`（HTTP / Database / SDK / Analytics / Deep Links 五类）；没有则在该文件补齐条目。契约工件随规格一起版本化，路径用 `.ai/specs/<feature>/contract.md` 或 OpenSpec 等价路径。
2. **契约评审**：由产品/架构角色确认三件事——字段与错误码语义、版本策略（兼容 / breaking）、双方的验收口径。契约未签收前，禁止进入两端实现。
3. **两阶段 commit**：
   - 阶段 A：只提交契约 + 可编译的骨架/mock（客户端用 fake response，服务端用 stub handler）。**先让两端对同一份契约绿起来**。
   - 阶段 B：各端按契约独立实现，契约文件本身不得在阶段 B 被某一端单独改写。
4. **契约测试**：必须有可执行证据——consumer-driven contract（如 Pact 类工具）或 schema 校验 + mock server 测试。口头约定、截图、"我记得对方改了"都不算证据。证据写入验证记录并挂到本次 PR 的检查项。
5. **变更闸门**：任一端需要改契约（加字段、改类型、改必填性、改错误码）时，**先改契约文件并重新走第 2 步**，再同步两端实现；禁止"悄悄改字段"让另一端在运行时才发现。
6. **回写事实**：契约稳定后更新 `.ai/project/references/api-contracts.md` 与画像 `last_verified`；若新增模块/类映射，一并更新 `.ai/project/references/module-map.md` / `key-classes.md`。

## 硬约束

- 不得凭空创造 API shape、schema、SDK 方法或事件名——契约必须以已有文件或人类确认为依据。
- 契约未签收，不得进入双端实现；无契约测试证据，Test 角色不得签收。
- 任一端的本地便利改动不得单方面改变契约；breaking change 必须显式标注版本策略。
- 本技能只定义流程；各栈"如何执行契约测试"写在对应 pack（backend / web / android），不要在这里展开栈细节。
- 契约属于项目事实：模板升级时不得被覆盖，见 `.ai/docs/proposals/template-vs-project-content.md`。

## 相关文件

- `.ai/project/references/api-contracts.md` — 契约模板（项目事实）
- `.ai/references/task-router.md` — 第 0 步 scope 声明与多栈分流
- `.ai/references/verification-standard.md` — 证据层级与 DoD
- `.ai/references/orchestration-contract.md` — 子任务 brief / deliverable / signoff
