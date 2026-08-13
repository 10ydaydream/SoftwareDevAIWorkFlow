# 实例：以「登录流程」跑通 role-first 拆分 / Worked Example — Login Flow

本文件用一个真实-sized 的 epic **登录流程（邮箱+密码 + 第三方 OAuth）** 演示 `android-orchestrator` 的 **role-first** 拆分、子任务契约（brief / deliverable）与门禁汇总。所有产物都是纯文本 / YAML，因此**同一份示例在任意加载 `AGENTS.md` 的 AI 工具下都可直接套用**（见文末「跨工具运行」）。

配套文件：
- `AGENTS.md` — 七类角色模型与跨工具角色约束（强制）。
- `.agent/skills/android-orchestrator/SKILL.md` — role-first 路由表。
- `.ai/references/orchestration-contract.md` — brief / deliverable / report 的 schema。

---

## 0. Epic 输入（用户原始需求）

> 给 App 加一个登录流程：邮箱+密码登录、错了要报错不跳转；接 Google / Apple 第三方登录；登录后进入主页。要有记住登录态、能退出。

注意：原始需求是模糊的自然语言，**没有「完成」定义、没有验收标准、没有模块边界**。这正是要先走 `android-requirements`（Product 角色）再拆分的原因。

---

## 1. Phase 0 — 需求与规格（Product 角色 → `android-requirements`）

产出 `specs/login-flow/requirements.md`，把模糊输入转成 EARS 验收标准，并生成 **需求 → 模块 → 测试** 追溯矩阵（节选）：

| ID | 需求（EARS） | 归属模块 | 验收测试 |
|---|---|---|---|
| REQ-1 | WHEN 用户输入正确凭据并点击登录, THE SYSTEM SHALL 进入主页 | feature/auth | T-UI-1 / E2E-1 |
| REQ-2 | IF 凭据错误, THE SYSTEM SHALL 显示错误态且不跳转 | feature/auth | T-UI-2 |
| REQ-3 | WHEN 用户点击 Google/Apple 登录, THE SYSTEM SHALL 拉起授权并回写 token | feature/auth | T-OAUTH-1 / E2E-2 |
| REQ-4 | WHEN 登录成功, THE SYSTEM SHALL 持久化登录态并在重启后保持 | feature/auth + :core:session | T-SESSION-1 |
| REQ-5 | WHEN 用户点击退出, THE SYSTEM SHALL 清除登录态回到登录页 | feature/auth | T-UI-3 |

> 此文件是后续所有子任务的真相来源。Dev / Test / Security / Performance 都引用它，不各自重新定义「完成」。

---

## 2. Phase 1 — role-first 拆分（Orchestrator）

先定**角色**，再定**技能**。下表是「先定角色」的结果（完整子任务约 8 个，这里列关键 6 个示意）：

| 子任务 | 角色 role | 技能 assigned_skill | 依赖 | 验收标准（来自 REQ） |
|---|---|---|---|---|
| T-000 | architecture | `android-architecture` | — | 设计 auth feature 模块边界、Session 归属、OAuth 回调路由 |
| T-001 | dev | `android-feature-dev` | T-000 | REQ-1/2/3/5：登录 UI + ViewModel + 登录态机 |
| T-002 | dev | `android-data-network` | T-000 | REQ-4：token 存储与刷新（**注意：不要明文存**） |
| T-003 | security | `android-security` | T-001,T-002 | 密钥/权限/数据存储/混淆评审 |
| T-004 | performance | `android-performance` | T-001 | 登录→主页冷启动、token 解密耗时不超预算 |
| T-005 | test | `android-e2e-acceptance` | T-001,T-002 | E2E 覆盖 REQ-1~5，独立签收 |

协作链：Product(T-000 规格) → Architecture(T-000) → Dev(T-001,T-002) → Test(T-005)；Security(T-003)、Performance(T-004) 可在 Dev 完成后并行评审。

---

## 3. 子任务 brief 样例（主 agent → 子 agent）

### T-002 · dev · `android-data-network`

```yaml
id: T-002
goal: "实现登录态持久化：token 的安全存储与静默刷新"
role: dev
assigned_skill: android-data-network
parent_epic: login-flow
depends_on: [T-000]
scope:
  modules: [":feature:auth:impl", ":core:session"]
  feature_root: feature/auth
  files_to_read:
    - .ai/references/module-map.md
    - specs/login-flow/requirements.md
    - specs/login-flow/design.md
acceptance_criteria:
  - "WHEN 登录成功, THE SYSTEM SHALL 持久化 token 并在重启后保持登录态"
  - "IF token 临近过期, THE SYSTEM SHALL 静默刷新且不中断用户"
constraints:
  - 遵循 AGENTS.md 硬约束与 project-rules.md
  - 禁止明文存储 token（命中即被 Security 门禁阻塞）
  - 不新增 public symbol
context_refs:
  - specs/login-flow/requirements.md#REQ-4
stop_conditions:
  - 新增跨 feature 依赖（:core:session 不得反向依赖 feature）
output_contract: deliverable
```

---

## 4. 子任务 deliverable 样例（子 agent → 主 agent）

### T-002 · dev（正常完成）

```yaml
id: T-002
role: dev
status: done
change_summary: "新增 SessionStore（EncryptedSharedPreferences）+ TokenRepository 静默刷新"
packaging_impact:
  feature_root: feature/auth
  new_files:
    - path: feature/auth/data/SessionStore.kt | layer=data | visibility=internal
    - path: :core:session/SessionProvider.kt | layer=api | visibility=public
  cross_feature: none
  public_surface: ":core:session 新增 public SessionProvider"
  core_sink: ":core:session 下沉 SessionProvider（已有两个真实调用方：auth / deeplink）"
verification:
  ran: "./gradlew :feature:auth:testDebugUnitTest"
  result: "9 passed"
  not_run_reason: null
risks: "EncryptedSharedPreferences 首启密钥生成依赖 Android Keystore；低版本需兜底"
artifacts:
  - feature/auth/data/SessionStore.kt
knowledge_updates: module-map.md (新增 :core:session 职责)
open_escalations: []
role_signoff:
  gate: none
  passed: null
  blockers: []
```

### T-003 · security（**门禁阻塞**——演示一票否决）

```yaml
id: T-003
role: security
status: blocked
change_summary: "评审 T-001/T-002 的安全与隐私"
packaging_impact: {feature_root: feature/auth, new_files: [], cross_feature: none, public_surface: none, core_sink: none}
verification:
  ran: "gitleaks detect --no-banner; ./gradlew dependencyCheckAnalyze"
  result: "gitleaks: 0 leak; OWASP-DC: 1 CVE(high) in transitive okhttp"
  not_run_reason: null
risks: "T-002 初版曾用明文 SharedPreferences 存 token，已被拦截；当前 EncryptedSharedPreferences 合规"
artifacts: []
knowledge_updates: none
open_escalations:
  - "命中 stop_condition：:core:session 新增 public SessionProvider → 已上报人类确认"
role_signoff:
  gate: security
  passed: false                 # 高危 → 一票否决
  blockers:
    - "B1: transitive okhttp CVE-2024-xxxx (high) 未修复 → 须升级或加白名单并说明"
    - "B2: SessionProvider 为新增 public symbol，须人类确认其归属与稳定性（stop condition）"
```

> **门禁效果**：`passed: false` 使 T-003 回到 `blocked`，主 agent 把 B1/B2 回流到 spec/design，而不是让 Dev 盲目重做。修复后重跑 Security 子任务，直到 `passed: true`。

### T-004 · performance（预算内通过）

```yaml
id: T-004
role: performance
status: done
change_summary: "测量登录→主页冷启动与 token 解密耗时"
packaging_impact: {feature_root: feature/auth, new_files: [], cross_feature: none, public_surface: none, core_sink: none}
verification:
  ran: "adb shell am start + 手动 50 次取均值；Macrobenchmark login→home"
  result: "cold_start=820ms（预算<=1000ms）；token_decrypt=12ms（预算<=30ms）"
  not_run_reason: null
risks: "仅 Pixel 7 真机；低端机未覆盖"
artifacts: []
knowledge_updates: "baseline 写入 specs/login-flow/perf-baseline.json"
open_escalations: []
role_signoff:
  gate: performance
  passed: true                  # 未超预算
  blockers: []
```

### T-005 · test（独立签收）

```yaml
id: T-005
role: test
status: done
change_summary: "E2E 覆盖 REQ-1~5；含错误态、OAuth 回写、退出清态"
packaging_impact: {feature_root: feature/auth, new_files: [], cross_feature: none, public_surface: none, core_sink: none}
verification:
  ran: "maestro test login_flow.yaml + ./gradlew :feature:auth:connectedDebugAndroidTest"
  result: "E2E 5/5 passed; 单元 21 passed"
  not_run_reason: null
risks: "OAuth 真机回写在 CI 需后端 stub"
artifacts: [specs/login-flow/e2e/login_flow.yaml]
knowledge_updates: none
open_escalations: []
role_signoff:
  gate: test
  passed: true                  # 质量签收（不可被 Dev 自验替代）
  blockers: []
```

---

## 5. Phase 3/4 — 聚合报告（主 agent 汇总 + 门禁）

```yaml
epic: login-flow
sub_tasks: [T-000, T-001, T-002, T-003, T-004, T-005]
consolidated_summary: "完成登录流程：邮箱密码 + 第三方 OAuth + 登录态持久化；token 走 EncryptedSharedPreferences"
packaging_impact:
  feature_roots: [feature/auth]
  public_surface_changes: [":core:session.SessionProvider (new public)"]
  cross_feature_deps: []
  core_sinks: [":core:session 下沉 SessionProvider"]
verification_matrix:
  unit: {cmd: "./gradlew :feature:auth:testDebugUnitTest", result: "30 passed"}
  lint: {cmd: "./gradlew lintDebug", result: "0 warnings"}
  assemble: {cmd: "./gradlew assembleDebug", result: "OK"}
  e2e_acceptance: {cmd: "maestro + connected", result: "5/5", coverage_vs_criteria: "REQ-1~5 全覆盖"}
cross_cutting_violations:
  - "T-002 与 T-004 均引用 SessionStore，命名一致，无冲突"
knowledge_updates: [module-map.md, specs/login-flow/perf-baseline.json]
residual_risks:
  - "okhttp CVE 待升级（B1 已回流，人类拍板）"
  - "低端机冷启动未覆盖"
open_items:
  - "人类确认 SessionProvider 是否作为稳定 public API（stop condition 上报）"
gate_checklist:
  test_signoff: true            # T-005 passed
  security_gate: false          # T-003 blocked → 全 epic 不得视为 done
  performance_gate: true        # T-004 passed
final_status: BLOCKED          # 安全门禁未过，整体阻塞，回流 design/spec
```

> **结论**：尽管 Dev/Test/Performance 都通过，只要 Security 门禁 `passed: false`，整个 epic 标记为 `BLOCKED`，不允许合并/发布。这正是「安全一票否决」在契约层的落地。

---

## 6. 跨工具运行说明

- **子任务契约是纯 YAML/Markdown**：brief 与 deliverable 不依赖任何工具私有格式。无论子任务跑在 WorkBuddy、Claude Code、Codex、Cursor、Gemini 还是 Copilot，只要该 agent 加载了 `AGENTS.md` 与 `.agent/skills/*`，就能读懂并按 schema 返回。
- **并行 vs 串行**：有 sub-agent 能力的工具（WorkBuddy / Claude Code / Codex）可把 T-001~T-005 真并行 spawn；无该能力的工具由单一 agent 按角色链**顺序扮演**（同一 agent 依次充当 dev → security → performance → test，每段都按对应 skill 的 SKILL.md 执行），门禁结论同样写进 `role_signoff`。
- **技能触发**：每个子任务的 `assigned_skill` 字段告诉 agent 去读哪个 `.agent/skills/<name>/SKILL.md`。各工具让"按角色自动触发技能"生效的方式见 [`.ai/references/tool-compatibility.md`](tool-compatibility.md) 的「技能层按角色自动触发（跨工具）」一节。

---

## 7. 关键要点回顾

1. **先定角色，再定技能**：拆分表第一列永远是 `role`，不是 `skill`。
2. **模糊需求先走 Product**：`android-requirements` 产出 REQ/EARS，是"完成"的唯一定义来源。
3. **门禁在契约层落地**：Test / Security / Performance 通过 `role_signoff.gate + passed` 表达否决权，主 agent 据此判定 epic 最终状态。
4. **stop condition 一律上报**：新增 public symbol、`:core:*` 下沉等必须人类确认，子 agent 不得自决。
5. **跨工具友好**：产物是纯文本，工具差异只体现在"是否真并行 spawn"，门禁结论结构不变。
