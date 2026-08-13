# Orchestration Contract / 子 Agent 任务契约

本文件定义 `android-orchestrator` 在拆分、派发、汇总时使用的一致格式。所有子 agent（无论由哪个 AI 工具运行）都必须用这些 schema 交换信息，保证"主 agent 能汇总、子 agent 能独立验证"。

## 0. Role assignment & chain / 角色分配与协作链

每个子任务必须带 `role` 字段，取值：`product | architecture | dev | test | release | security | performance`。
拆分遵循 **role-first**：主 agent 先按七类资深角色切分，再为每类角色选对应技能（见 `android-orchestrator` 的 Role→Skill 路由表）。

协作链（权威顺序）：
**产品 Product → 架构 Architecture → 开发 Dev → 测试 Test →（发布 Release / 安全 Security / 性能 Performance 并行评审）**

- 依赖顺序强制：Dev 子任务依赖 Product 的 `requirements.md` 与 Architecture 的 `design.md`；Test 子任务依赖 Dev 完成物。
- 安全 / 性能 门禁可在任何子任务触发；命中即 `blocked`/`escalated`，回流 spec/design。
- Test sign-off 独立于 Dev，不被开发自验替代（见第 2、4 节）。

## 1. Sub-task Brief（主 agent → 子 agent）

子 agent 收到的唯一输入。用 YAML 或 Markdown 表格均可，但字段必须齐全。

```yaml
id: T-001
goal: "实现登录 feature 的 UI State 与 ViewModel"
role: dev                       # 必填：product|architecture|dev|test|release|security|performance
assigned_skill: android-feature-dev
parent_epic: login-flow
depends_on: [T-000]            # 依赖的其它子任务 id；无则空
scope:
  modules: [":feature:auth:impl", ":feature:auth:api"]
  feature_root: "feature/auth"
  files_to_read:
    - .ai/references/module-map.md
    - feature/auth/api/AuthApi.kt
acceptance_criteria:           # 优先 EARS；见 android-requirements
  - "WHEN 用户输入正确凭据并点击登录, THE SYSTEM SHALL 进入主页"
  - "IF 凭据错误, THE SYSTEM SHALL 显示错误态且不跳转"
constraints:
  - 遵循 AGENTS.md 硬约束与 project-rules.md
  - 不新增 public symbol（除非先确认）
context_refs:
  - specs/login-flow/requirements.md
  - specs/login-flow/design.md
stop_conditions:               # 命中即停止并上报，不自行决定
  - 新增 public API
  - 新增跨 feature 依赖
output_contract: deliverable   # 见第 2 节
```

## 2. Sub-agent Deliverable（子 agent → 主 agent）

每个子任务必须返回此结构，禁止只返回自由文本。

```yaml
id: T-001
role: dev                       # 与 brief 一致
status: done | blocked | escalated
change_summary: "新增 LoginRoute/Screen/ViewModel；实现登录态机"
packaging_impact:
  feature_root: feature/auth
  new_files:
    - path: feature/auth/ui/login/LoginViewModel.kt | layer=ui | visibility=internal
  cross_feature: none
  public_surface: none
  core_sink: none
verification:
  ran: "./gradlew :feature:auth:testDebugUnitTest"
  result: "12 passed"
  not_run_reason: null
risks: "未跑真机；登录成功态依赖后端 stub"
artifacts:
  - feature/auth/ui/login/LoginViewModel.kt
knowledge_updates: none
open_escalations: []           # 命中的 stop_conditions 写这里
role_signoff:                  # 仅 Test/Security/Performance 角色需填写；其余填 null
  gate: test | security | performance | none
  passed: true | false | null
  blockers: []                 # 未通过时列出阻塞项
```

## 3. Aggregation Report（主 agent 汇总）

```yaml
epic: login-flow
sub_tasks: [T-000, T-001, T-002]
consolidated_summary: "..."
packaging_impact:
  feature_roots: [feature/auth]
  public_surface_changes: []
  cross_feature_deps: []
  core_sinks: []
verification_matrix:
  unit: {cmd, result}
  lint: {cmd, result}
  assemble: {cmd, result}
  e2e_acceptance: {cmd, result, coverage_vs_criteria}
cross_cutting_violations:       # 中心化检查发现的冲突
  - "T-002 与 T-003 各自新增了同名的 SessionMapper → 需合并"
knowledge_updates: [module-map.md]
residual_risks: [...]
open_items: [...]
```

## 4. Gate checklist（Phase 4 门禁）

- [ ] 每个子任务的 acceptance_criteria 都有对应验证（单元/集成/E2E）
- [ ] 无未解决的 PBF / module-map 违规
- [ ] 无未上报的 stop_condition（public symbol / 跨 feature / core sink / schema / route / DI）
- [ ] 混淆相关类已 `@Keep`（如涉及反射/序列化/Manifest/DI/JNI/WebView）
- [ ] 子 agent 之间无重复实现或冲突命名
- [ ] 项目事实变化已写回 `.ai/references/*`
- [ ] **测试独立签收通过（Test sign-off）**：验收标准由 Test 角色独立确认，未被开发自验替代
- [ ] **安全门禁通过**（如涉及密钥/权限/数据/混淆）：无高危未修复项
- [ ] **性能门禁通过**（如涉及关键路径/启动/大列表）：未超出性能预算
- [ ] 任一门禁未过 → 回到 spec/design，而不是重新生成
```
