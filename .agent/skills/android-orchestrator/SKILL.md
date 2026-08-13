---
name: android-orchestrator
description: Use when a task is large, multi-module, multi-feature, or spans multiple roles/skills and needs role-first decomposition (assign each slice to one of seven senior roles, then pick its skill), delegation to sub-agents/skills, and aggregation of results behind a single verification gate that enforces Test sign-off and Security/Performance gates. Acts as the main agent / orchestration layer.
role: orchestrator
---

# Android Orchestrator / 主 Agent 编排层

Use this skill when a task is too large or too cross-cutting for a single linear pass: multi-feature epics, cross-module refactors, "build this whole flow" requests, or any work that should draw on several specialist skills (`android-architecture`, `android-feature-dev`, `android-ui-platform`, `android-data-network`, `android-refactor`, `android-bugfix`, `android-test-gen`, `android-requirements`, `android-e2e-acceptance`, `android-security`, `android-performance`).

Always follow `AGENTS.md` first.
始终优先遵循 `AGENTS.md`。

## What this skill is (and is not)

- It is the **orchestration layer**: it decomposes a big task **role-first** — it first splits the work across the seven senior roles (Product, Architecture, Dev, Test, Release, Security, Performance), then picks the specialist skill for each role — dispatches scoped sub-tasks to the right role+skill (which may run in a sub-agent / separate context / different AI tool), and aggregates the results behind one verification gate that enforces Test sign-off and Security/Performance gates.
- It is **not** a replacement for the specialist skills. The orchestrator delegates; the specialists execute.
- It is **tool-neutral**. Any AI coding tool that can read `AGENTS.md` can act as the orchestrator or as a sub-agent. When several tools are available, pick the strongest model for reasoning-heavy sub-tasks (requirements, architecture, complex bugs) and faster/cheaper models for boilerplate, test scaffolding, and docs (see README "模型选择建议").

## Workflow / 工作流

1. **Load context.** Read `AGENTS.md`, `.ai/rules/`, the relevant `.ai/references/`, and `.ai/references/orchestration-contract.md`.
2. **Phase 0 — Scope & spec (if not already given).** For any non-trivial task, first run `android-requirements` (or accept a provided spec). Produce / confirm `specs/<feature>/requirements.md` (+ `design.md`, `tasks.md`). Do not decompose until the spec's acceptance criteria are clear.
3. **Phase 1 — Decompose (role-first).** Break the spec into atomic sub-tasks. **Assign each sub-task a `role` first** (one of the seven senior roles), then pick the specialist skill for that role (see the Role→Skill routing table). Each sub-task has a bounded scope (modules/files), explicit acceptance criteria (prefer EARS), and listed constraints + context references. Respect the role chain and dependencies (Dev waits on Product+Architecture; Test waits on Dev; Security/Performance may run in parallel). See the decomposition rules and Role Chain in `.ai/references/orchestration-contract.md`.
4. **Phase 2 — Dispatch.** For each sub-task, assemble a **sub-task brief** from the contract schema and hand it to the assigned specialist skill (in a sub-agent / separate context / the most suitable AI tool). Each sub-agent must return the **sub-agent deliverable** schema, not free-form text.
5. **Phase 3 — Aggregate.** Collect sub-agent deliverables. Run cross-cutting checks centrally: PBF / module-map violations, new public symbols / cross-feature deps / `:core:*` sinks (escalate per `AGENTS.md` stop conditions), obfuscation `@Keep` impact, duplicated work between sub-agents. Merge into one **orchestration report**.
6. **Phase 4 — Verification gate.** Run the project's verification (unit, lint, assemble) and, for user-facing or cross-module change, `android-e2e-acceptance`. A sub-task that fails its acceptance criteria loops back to the spec/design — not to blind regeneration.
7. **Phase 5 — Knowledge & report.** Update `.ai/references/*` if project facts changed. Return the final orchestration report (consolidated change summary, packaging impact, verification matrix, residual risks, knowledge updates, open items).

## Decomposition rules / 拆分规则

- One sub-task = one role = one specialist skill = one bounded scope. Do not mix roles (e.g. Dev + Test, or Dev + Release) in one sub-task unless the slice is genuinely tiny. Tag every brief with its `role`.
- Keep sub-tasks independently verifiable so they can run in parallel without shared mutable state.
- Hand off **context, not assumptions**: each brief carries the exact files to read, the constraints to honor, and the acceptance criteria to meet.
- Anything that hits an `AGENTS.md` stop condition (new public API, cross-feature dep, `:core:*` sink, schema/route/deep-link change, DI change) must be escalated to the human before a sub-agent proceeds.

## Role-based routing / 角色化路由

拆分与派发遵循 **role-first**：先定角色，再定技能。角色→技能的默认映射（可按项目覆盖）：

| 角色 Role | 负责阶段 / 默认技能 | 说明 |
|---|---|---|
| 产品 Product | Phase 0 · `android-requirements` | 定义 done、EARS 验收标准、追溯矩阵 |
| 架构 Tech Lead | Phase 0/1 · `android-architecture` | 设计、模块边界、依赖方向 |
| 开发 Dev | Phase 2 · `android-feature-dev` / `android-ui-platform` / `android-data-network` / `android-refactor` / `android-bugfix` | 按 spec 实现 |
| 测试 Test | Phase 3/4 · `android-test-gen` / `android-e2e-acceptance` | 测试设计、执行、独立签收（`test_signoff`） |
| 发布 DevOps | Phase 5 · `android-quality-release` | 构建、CI/CD、发布、回滚 |
| 安全与隐私 Security | 跨阶段 · `android-security` | 密钥/权限/数据/混淆；高危一票否决 |
| 性能 / SRE | 跨阶段 · `android-performance` | 性能预算/稳定性；超预算一票否决 |

角色协作链（权威顺序）：**产品 → 架构 → 开发 → 测试 →（发布 / 安全 / 性能 并行评审）**。
- 安全与性能由独立技能 `android-security` / `android-performance` 承担；主 agent 派发对应子任务，子任务在 deliverable 的 `role_signoff` 中返回 gate 结论（gate=security/performance）。
- 任意角色命中 `AGENTS.md` stop condition 必须上报人类，不得自行决定。

## Related skills / 相关技能

- `android-requirements` — Phase 0 spec & decomposition input.
- `android-architecture`, `android-feature-dev`, `android-ui-platform`, `android-data-network`, `android-refactor`, `android-bugfix`, `android-test-gen` — specialist executors.
- `android-e2e-acceptance` — Phase 4 verification gate.
- `android-security`, `android-performance` — Security / Performance role gates (独立签收 `role_signoff`).
- `.ai/references/orchestration-contract.md` — the brief / deliverable / report schemas used here.

## Output / 输出

Return an **orchestration report** with at least:

```md
Epic / task: {summary}
Sub-tasks executed:
- {id} | skill={...} | scope={modules} | status={done|blocked|escalated}
Consolidated change summary: {what changed across the epic}
Packaging impact: {feature roots, public surface, cross-feature, core sinks}
Verification matrix:
- unit/lint/assemble: {cmd + result}
- e2e/acceptance: {cmd + result}, coverage vs acceptance criteria
Cross-cutting violations found/fixed: {list}
Knowledge updates: {references changed}
Residual risks / open items: {list}
```

Always escalate anything the human must decide; never silently resolve an `AGENTS.md` stop condition.
