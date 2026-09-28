---
name: android-orchestrator
description: Use when a task is large, multi-module, multi-feature, or spans multiple roles/skills and needs role-first decomposition (assign each slice to one of seven senior roles, then pick its skill), delegation to sub-agents/skills, and aggregation of results behind a single verification gate that enforces Test sign-off and Security/Performance gates. Acts as the main agent / orchestration layer.
role: orchestrator
---
# 主 Agent 编排层
当任务过大或跨面太广、单次线性推进难以胜任时使用：多 feature epic、跨模块重构、"搭整套流程" 类需求，或需要调用多个专家技能（`android-architecture`、`android-feature-dev`、`android-ui-platform`、`android-data-network`、`android-refactor`、`android-bugfix`、`android-test-gen`、`android-requirements`、`android-e2e-acceptance`、`android-security`、`android-performance`）的工作。
始终优先遵循 `AGENTS.md`。
## 本技能是什么（以及不是什么）
- 它是**编排层**：以 **role-first** 把大任务拆分——先按七类资深角色（产品、架构、开发、测试、发布、安全、性能）切分，再为每类角色选对应专家技能——把范围明确的子任务派发给正确的 角色+技能（可在 sub-agent / 独立上下文 / 不同 AI 工具中运行），并在一道验证门禁后汇总结果，强制 Test sign-off 与安全/性能门禁。
- 它**工具无关**。任何能读取 `AGENTS.md` 的 AI 编码工具都能充当编排层或子 agent。若有多个工具可用，推理重的子任务（需求、架构、复杂 bug）用最强模型，样板/测试脚手架/文档用更快或更便宜的模型（见 README「模型选择建议」）。
1. **加载上下文。** 阅读 `AGENTS.md`、`.ai/rules/`、相关 `.ai/references/`，以及 `.ai/references/orchestration-contract.md`。
2. **Phase 0 — 范围与规格（若未给定）。** 任何非平凡任务先跑 `android-requirements`（或接受既有规格）。产出/确认 `.ai/specs/<feature>/requirements.md`（+ `design.md`、`tasks.md`）。规格的验收标准明确前不要拆分。
3. **Phase 1 — 拆分（role-first）。** 把规格拆成原子子任务。**先给每个子任务定 `role`**（七类角色之一），再为该角色选专家技能（见 角色→技能 路由表）。每个子任务范围有限（模块/文件）、验收标准明确（优先 EARS）、约束与上下文引用已列出。遵循角色链与依赖（开发等产品在+架构；测试等开发；安全/性能可并行）。拆分规则与角色链见 `.ai/references/orchestration-contract.md`。
4. **Phase 2 — 派发。** 每个子任务按契约 schema 组装一份 **sub-task brief**，交给对应的专家技能（在 sub-agent / 独立上下文 / 最合适的 AI 工具中执行）。每个子 agent 必须返回 **sub-agent deliverable** 结构，而非自由文本。
5. **Phase 3 — 汇总。** 收集各子 agent 的 deliverable。集中做跨面检查：PBF / module-map 违规、新增 public 符号 / 跨 feature 依赖 / `:core:*` 下沉（按 `AGENTS.md` stop condition 上报）、混淆 `@Keep` 影响、子 agent 间重复工作。合并为一份 **orchestration report**。
6. **Phase 4 — 验证门禁。** 跑项目验证（unit、lint、assemble）；面向用户或跨模块的改动还要跑 `android-e2e-acceptance`。未过验收标准的子任务回流到 spec/design，而非盲目重新生成。
7. **Phase 5 — 知识与报告。** 项目事实变化则更新 `.ai/references/*`。返回最终编排报告（合并改动摘要、分包影响、验证矩阵、剩余风险、知识更新、待办）。
## 拆分规则
- 一个子任务 = 一个角色 = 一个专家技能 = 一个有限范围。除非切片确实极小，否则不要把多角色（如 开发+测试、开发+发布）混在一个子任务里。每个 brief 标注其 `role`。
- 子任务各自可独立验证，便于并行且无共享可变状态。
- 交接**上下文而非假设**：每个 brief 自带要读的文件、须遵守的约束与须满足的验收标准。
- 任何命中 `AGENTS.md` stop condition（新增 public API、跨 feature 依赖、`:core:*` 下沉、schema/route/deep-link 变更、DI 变更）的子任务，必须先上报人类，子 agent 方可继续。
## 角色化路由
拆分与派发遵循 **role-first**：先定角色，再定技能。角色→技能的默认映射（可按项目覆盖）：
| 角色 Role | 负责阶段 / 默认技能 | 说明 |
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
## 相关技能
- `android-requirements` — Phase 0 规格与拆分输入。
- `android-architecture`、`android-feature-dev`、`android-ui-platform`、`android-data-network`、`android-refactor`、`android-bugfix`、`android-test-gen` — 专家执行技能。
- 性能角色门禁（独立签收 `role_signoff`）。
- `.ai/references/orchestration-contract.md` — 本技能使用的 brief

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
