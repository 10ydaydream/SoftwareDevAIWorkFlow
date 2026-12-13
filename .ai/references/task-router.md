# Task Router 任务分流

Task Router 是每次任务开始前的**第一道决策**，只回答一个问题：

> **这个任务应该使用多强的工程流程？**

它不解决问题，也不写代码。它决定本次任务走 Simple / Normal / Complex 哪条车道，需要哪些角色与技能，是否需要 durable specification，验证强度，以及**人工必须介入到多深（监督级别）**。目的是让「简单任务不被过度流程化，复杂任务不被轻率跳过」。

## 0. 第 0 步：读画像与能力档案

**先读两份声明，再评估维度。** 因为"有哪些技能可用"由项目画像决定，"该被人工介入到多深"
由能力档案决定——都不是 Router 临时判断的。

### 0A 读 `.ai/project/project-profile.yml` —— 决定加载哪些能力包 / 信任哪些工具桥接

```yaml
# .ai/project/project-profile.yml
stacks: [android]                            # 启用的能力包；内核始终加载
tools: [workbuddy, cursor]                   # 本项目实际使用的 AI 工具；缺省＝全开
kernel_skills_dir: .ai/skills/kernel
pack_dirs: {}                                # 仅在 pack 目录名不符合约定时登记
last_verified: 2026-09-28
```

读取顺序与动作：

1. **没有画像文件**：按"仅内核 + 不假设任何工具"处理（`stacks: []`），并在结论里标注 `profile: missing`，提示人类补画像或运行 `.ai/scripts/detect_stack.py`。
2. **有画像**：`stacks` 是本次可用的能力包白名单。只加载这些 pack 的技能 + 内核技能；**不要加载未启用的 pack**（未启用的 pack 通常连桥接文件都不存在，见 `.ai/references/packs.md` 第 7 节）。
3. **工具范围同理**：`tools` 是本项目实际使用的工具白名单。未列入的工具**其桥接文件不应存在**，不要为它临时创建配置；发现磁盘上有未列入工具的桥接目录（如没勾 `cursor` 却有 `.cursor/`），说明画像与事实不符 → 上报人类并提示重跑 `.ai/scripts/gen_bridges.py`。
4. **任务涉及多个栈**（如 Android + 后端）：`stacks` 里已声明的 pack 都可以用；若任务需要未声明的栈，先**上报人类**改画像，不要临时跨界。在路由结论里显式写出 `scope: [android, backend, web]`（本次实际涉及的栈），不得只写"多栈"含糊带过。**只要 scope 含 ≥2 个栈且变更触及对外契约（API / schema / 事件 / 深链），必须加载内核技能 `api-contract-first`**：先锁契约再两端实现，采用契约骨架与实现分离的两阶段 commit，并用契约测试作为 Test 签收证据（见 `.ai/skills/kernel/api-contract-first/SKILL.md`）。
5. **不要靠猜测判断项目类型**：画像缺失或与代码事实明显不符时，用 `.ai/scripts/detect_stack.py` 探测并把结果交人类确认，再写回画像并更新 `last_verified`。

> 边界判据（内核 / 能力包怎么分）见 `.ai/references/packs.md`。简单说：能被 ≥2 个栈用到且与框架无关的东西在内核；只服务一个栈的在 pack。
> 为什么"工具也要显式声明"：工具配置只能在项目根的固定路径生效（`.cursor/rules/`、`.workbuddy/skills/` …），多开一个工具就在项目根多留一份产物；显式声明是让项目根保持干净的唯一手段（见 `packs.md` 第 7.1 节）。

### 0B 读 `.ai/project/model-profile.yml`（+ `.ai/model-catalog.yml`）—— 决定监督级别

车道回答"这个任务值得多强的流程"；监督级别回答"这个执行者值得多强的信任，人工必须介入到多深"。
两者独立：Strict 验证 + OV0 是可能的。

1. **先定 `stressed_axes`**：本任务真正压测哪几条轴。默认**全部六条**（最保守）；
   只有在能给出理由时才收窄，且不得剔除相关轴：
   - 跨模块 / 重构 / 迁移 → 必含 `long_context_topology`
   - 存量代码改动（绝大多数）→ 必含 `change_minimality`、`instruction_adherence`
   - 需要验证（所有任务）→ 必含 `tool_loop`、`verification_rigor`
   - 写新代码 → 必含 `stack_correctness`
2. **取轴评级**：按 `.ai/project/model-profile.yml` 中本 agent 块的 `rating_source` 决定来源——
   `probe`（本项目探测，最高权威）/ `declaration`（人工声明）/ `none`（走 catalog 外部先验）。
   取不到按 `low`；来源为榜单且 `evidence_grade: self_reported` 时该轴**封顶 medium**。
   过期（`generated_at` 超出 `stale_after_days`）的 catalog 不用于提升信任。
3. **算 `trust`**：`trust = min(各 stressed_axes 评级)`——链条强度等于最弱一环。
   未登记 agent 用 `default_trust`（low）。
4. **查矩阵得 `oversight`**（详细口径见 `.ai/references/model-capability.md` 第 4 节）：

   | 暴露度 \ 可信度 | 高 | 中 | 低 |
   | --- | --- | --- | --- |
   | 低 | OV0 | OV0 | OV1 |
   | 中 | OV1 | OV2 | OV3 |
   | 高 | OV2 | OV3 | OV3+ |

5. **施加硬地板**：人工审批 7 项与 stop condition 一律**至少 OV2**，
   且不可逆操作仍须人类执行——**可信度不能解锁不可逆操作**。
6. **写进结论**：`trust` / `oversight` / `stressed_axes` / `human_gates`，
   并给出 `capability_reason`（引用命中的轴与来源）。

> **禁止**：由模型自评能力并据此决定监督级别；用平均值代替 `min`；把榜单当结论；
> 为降低监督级别而收窄 `stressed_axes`。详见 `model-capability.md` 第 0 节与第 9 节。

## 1. 核心原则

1. **Simple Task → Simple Workflow**：不要因为用了 AI Agent，就把简单任务强行变成复杂流程。
2. **Normal Task → Skills-driven Workflow**：按需加载相关技能，不加载全部。
3. **Complex Task → Orchestrated Workflow**：交给 `android-orchestrator` 走完整七角色流水线。
4. **Ambiguous Requirement → Clarification**：需求歧义先澄清，再决定车道。
5. **Durable Specification Needed → OpenSpec**：只在值得长期维护时才固化规格。
6. **Implementation 必须有 Verification**：任何车道都不能跳过验证。
7. **Verification 失败必须继续 Debug**，而不是宣称完成。
8. **AI 负责执行，人负责关键决策与风险边界。**
9. **执行者能力决定监督级别**：同一个任务，已探测可信的执行者可以自主跑完，未经验证的执行者必须被拆成小步逐步确认。可信度只能放宽**可逆、可验证**工作的自主度，不能解锁不可逆操作。

> 一句话：**正确分流、最小必要流程、明确 specification、实际 verification、风险驱动测试。**

## 2. 评估维度

Router 先评估以下维度，再给结论。不确定的维度宁可往高估一级（保守分流）。

评估的**输入**来自 `.ai/references/goal-brief.md` 的七字段（目标 / 动因 / 现状 / 边界 / 验收 / 约束 / 停止点）。字段缺失本身就是信号：**关键字段（边界、验收）缺失时，`ambiguity` 不得低于 `medium`**；`边界` 完全缺失时不得分流到 Simple。

| 维度 | 说明 | 高信号（倾向 Complex） |
| --- | --- | --- |
| Scope | 修改范围 | 跨模块、跨 feature、跨仓库 |
| Ambiguity | 需求歧义 | 用户只给了目标，没给验收标准 |
| Architecture Impact | 架构影响 | 改变模块边界、依赖方向、分包规范 |
| Risk | 业务 / 数据 / 安全风险 | 支付、权限、隐私、数据迁移 |
| Reversibility | 可回滚性 | 难以回滚、影响已发布产物 |
| Test Complexity | 测试复杂度 | 需要 E2E / 真机 / 多 ABI 验证 |
| Domain Complexity | 领域复杂度 | 涉及复杂业务规则或跨领域建模 |
| Cross-module | 是否跨模块 | 命中跨 feature 依赖或 `:core:*` 下沉 |
| Dependency Impact | 依赖影响 | 新增/升级依赖、影响第三方 AAR |
| Long-running | 是否长时间自主执行 | 多阶段实施、需多 agent 协作 |

## 3. 三级分类

| | Simple | Normal | Complex |
| --- | --- | --- | --- |
| 典型特征 | 单文件或少量文件、需求明确、不改架构、风险低、可快速验证 | 多文件修改、需要 codebase exploration、可能需要 design decision、需要测试 | 跨模块、architecture change、migration、高风险行为修改、大规模 refactor、多阶段实施 |
| 例子 | 改文案、修 typo、加 null check、调 UI 属性 | 新增登录重试、给 App 加图片缓存 | 支付域迁移、network layer 重构、NDK 16 KB page alignment |
| 角色 | 开发（单角色） | 开发 + 架构（按需 + 测试） | 全七角色协作链 |
| 技能 | 无 / 直接执行 | 按需选 1-3 个专家技能 | `android-orchestrator` 编排 + role-first 拆分 |
| OpenSpec | 不需要 | 按需（Optional / Recommended） | 需要时 Required |
| 验证强度 | Basic | Standard | Strict |
| 车道流程 | Inspect → Implement → Test → Verify | Router → Inspect → Clarify → 选技能 → OpenSpec? → Implement → Test → Verify → Review | 见 `android-orchestrator` 的 Phase 0-5 |

> 与既有体系的关系：**Complex 车道就是原有的编排模式（`android-orchestrator`）**；本文件补充的是 Simple / Normal 两条轻量车道，以及"何时才升到 Complex"的判据。

## 4. 决策算法

```text
classify(task)

if task.isSimple():
    use Direct Workflow

elif task.isNormal():
    if task.isAmbiguous():
        clarify / requirement-analysis
    if task.needsDurableSpec():
        use openspec
    select relevant skills (1-3)
    implement
    verify

else:
    use android-orchestrator          # Complex：role-first 编排
    if task.needsDurableSpec():
        use openspec
    implement
    verify
    review

# 所有车道最终统一汇入
→ Verification → Code Review（按风险）→ Ship
```

## 5. Router 输出（契约）

Router 结论用纯 YAML 返回，与 `.ai/references/orchestration-contract.md` 风格一致，可跨工具传递：

```yaml
task_router:
  mode: simple | normal | complex      # 车道
  risk: low | medium | high
  ambiguity: low | medium | high
  architecture_impact: none | low | high
  open_spec: not_needed | optional | required
  verification_level: basic | standard | strict
  packs: []                            # 本任务实际用到的能力包（取自 .ai/project/project-profile.yml 的 stacks）
  tools: []                            # 本项目启用的 AI 工具（取自同文件的 tools；缺省＝全开）
  profile: ok | missing                # 画像是否存在；missing 时仅内核可用
  # 第二条轴：执行者能力与监督级别（见 .ai/references/model-capability.md）
  agent: "..."                         # 命中的 .ai/project/model-profile.yml agent 块（未命中写 unregistered）
  trust: high | medium | low           # = min(stressed_axes 的轴评级)
  stressed_axes: []                    # 本任务压测的轴；默认全部六条
  oversight: OV0 | OV1 | OV2 | OV3 | OV3+
  human_gates: []                      # 需要人工确认的具体节点
  capability_reason: "..."             # 信任与监督级别的依据（引用轴与来源）
  roles: []                            # 需要哪些角色
  required_skills: []                  # 需要哪些技能（内核 + 已启用 pack 内）
  recommended_workflow: "..."          # 一句话说明走哪条车道
  reason: "..."                        # 分流理由（引用命中的维度）
  open_questions: []                   # 需人类澄清的问题（若有）
```

## 6. OpenSpec 使用判据

**推荐使用**（固化规格的收益 > 文档成本）：

- 行为变化重要：登录 / 支付 / 权限策略 / 数据迁移 / API contract 修改。
- 未来可能继续维护：核心业务规则、长期 feature、公共 SDK、跨团队 API。
- Agent 需要长时间工作：规格作为稳定 context。
- 多人协作：规格作为 shared source of truth。

**不建议使用**（会产生不必要的 process overhead）：

- 改 typo、改颜色、修明显的 null pointer、改 log 文案。

> 对应反模式：**所有任务都写 OpenSpec**（文档开销、低 ROI）。详见 `.ai/references/anti-patterns.md`。
> android 能力包的等价物：`android-requirements` 产出 `.ai/specs/<feature>/`；内核的等价物：`openspec` 产出 `.ai/openspec/<feature>/`。

## 7. 分流示例

| 任务 | mode | risk | open_spec | verification | roles / skills |
| --- | --- | --- | --- | --- | --- |
| 把登录按钮文字从「登录」改成「立即登录」 | simple | low | not_needed | basic | 开发（直接执行） |
| 登录失败后允许重试 3 次 | normal | medium | optional | standard | 产品 + 开发（`requirement-analysis` + `implementation` + `testing`） |
| 给 Android App 增加图片缓存 | normal | medium | recommended | standard | 产品 + 架构 + 开发 + 测试 |
| 把现有支付架构迁移到新的 Payment Domain | complex | high | required | strict | 全七角色（`android-orchestrator`） |
| 解决 Android 16 KB page alignment warning | complex | high | required | strict | 架构 + 开发 + 测试 + 性能（ELF / 多 ABI 验证） |
| 修一个偶发 crash（有 stacktrace） | normal | medium | not_needed | standard | 开发（`debug` / `android-bugfix`，须复现 + 回归测试） |

监督级别随可信度变化的同一任务（`trust` 由第 2 节算出，此处只演示矩阵效果）：

| 任务 | 暴露度 | trust | oversight | human_gates |
| --- | --- | --- | --- | --- |
| 改登录按钮文案 | 低 | 高 / 中 | OV0 | 完成后审 diff |
| 改登录按钮文案 | 低 | 低（未探测模型） | OV1 | 执行前批计划（≤5 行）+ 完成后审 diff |
| 给 App 加图片缓存 | 中 | 中（仅榜单先验） | OV2 | 计划门 + 命中 stop condition 的每一步 |
| 支付域迁移 | 高 | 高（已探测 + 本项目实测） | OV2 | 计划门 + 每一步 + 硬地板（迁移须人类执行） |
| 支付域迁移 | 高 | 低 | OV3+ | 人类先定接口与边界；每步提案 + 证据后确认 |

## 8. 硬约束

- **不确定就往高一级分流**，但不得"一切皆 Complex"制造 ceremony。
- 分流结论必须写出 `reason`，引用命中的维度，不得只给结论。
- 需求歧义时，**优先检查 repository**；repository 能回答的不要问用户（见 `.ai/references/prompt-templates.md`）。
- 任何车道都不得省略验证；`strict` 车道不得省略 Test sign-off / Security / Performance 门禁。
- 命中 `AGENTS.md` stop condition（新 public API、跨 feature 依赖、`:core:*` 下沉、schema/route/DI 变更）时，无论哪条车道一律上报人类。
- **监督级别不得自评**：`trust` 只能来自 `.ai/project/model-profile.yml` 的 `probe` / `declaration`，或 `.ai/model-catalog.yml` 的外部先验；模型自述不属于任何一级。
- **棘轮单向**：监督级别可自动**升**（命中 incident），但**降**必须由人类显式操作 + 新探测证据。
- **硬地板不可放宽**：人工审批 7 项与 stop condition 至少 OV2；可信度不能解锁不可逆操作。
- **不得为降低监督级别而收窄 `stressed_axes`**；收窄必须给出理由。

## 相关文件

- `.ai/references/goal-brief.md` — 目标描述七字段（本文件评估维度的输入）。
- `.ai/references/verification-standard.md` — 三级验证与证据层级、DoD。
- `.ai/references/model-capability.md` — 六轴能力、可信度算法、监督级别 OV0–OV3+、棘轮规则。
- `.ai/project/model-profile.yml` / `.ai/model-catalog.yml` — 本地能力真源与外部先验目录。
- `.ai/references/anti-patterns.md` — 反模式与人工审批清单。
- `.ai/references/prompt-templates.md` — 可复制的 Router / 标准 / 复杂任务 prompt。
- `.ai/references/orchestration-contract.md` — Complex 车道的 brief / deliverable / role_signoff 契约。
- `.ai/skills/kernel/task-router/SKILL.md` — 本规范的可触发技能形态。
- `AGENTS.md` — 角色模型、硬约束与 stop condition。
