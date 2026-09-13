# Task Router 任务分流

Task Router 是每次任务开始前的**第一道决策**，只回答一个问题：

> **这个任务应该使用多强的工程流程？**

它不解决问题，也不写代码。它决定本次任务走 Simple / Normal / Complex 哪条车道，需要哪些角色与技能，是否需要 durable specification，以及验证强度。目的是让「简单任务不被过度流程化，复杂任务不被轻率跳过」。

## 0. 第 0 步：读项目画像，确定加载哪些能力包

**先读 `project-profile.yml`，再评估维度。** 因为"有哪些技能可用"由项目画像决定，不是由 Router 临时判断。

```yaml
# project-profile.yml
stacks: [android]              # 启用的能力包；内核始终加载
kernel_skills_dir: .agent/skills-generic
pack_dirs:
  android: .agent/skills
last_verified: 2026-09-13
```

读取顺序与动作：

1. **没有画像文件**：按"仅内核"处理（`stacks: []`），并在结论里标注 `profile: missing`，提示人类补画像或运行 `.ai/scripts/detect_stack.py`。
2. **有画像**：`stacks` 就是本次可用的能力包白名单。只加载这些 pack 的技能 + 内核技能；**不要加载未启用的 pack**（未启用的 pack 通常连桥接文件都不存在，见 `.ai/references/packs.md` 第 7 节）。
3. **任务涉及多个栈**（如 Android + 后端）：`stacks` 里已声明的 pack 都可以用；若任务需要未声明的栈，先**上报人类**改画像，不要临时跨界。
4. **不要靠猜测判断项目类型**：画像缺失或与代码事实明显不符时，用 `.ai/scripts/detect_stack.py` 探测并把结果交人类确认，再写回画像并更新 `last_verified`。

> 边界判据（内核 / 能力包怎么分）见 `.ai/references/packs.md`。简单说：能被 ≥2 个栈用到且与框架无关的东西在内核；只服务一个栈的在 pack。

## 1. 核心原则

1. **Simple Task → Simple Workflow**：不要因为用了 AI Agent，就把简单任务强行变成复杂流程。
2. **Normal Task → Skills-driven Workflow**：按需加载相关技能，不加载全部。
3. **Complex Task → Orchestrated Workflow**：交给 `android-orchestrator` 走完整七角色流水线。
4. **Ambiguous Requirement → Clarification**：需求歧义先澄清，再决定车道。
5. **Durable Specification Needed → OpenSpec**：只在值得长期维护时才固化规格。
6. **Implementation 必须有 Verification**：任何车道都不能跳过验证。
7. **Verification 失败必须继续 Debug**，而不是宣称完成。
8. **AI 负责执行，人负责关键决策与风险边界。**

> 一句话：**正确分流、最小必要流程、明确 specification、实际 verification、风险驱动测试。**

## 2. 评估维度

Router 先评估以下维度，再给结论。不确定的维度宁可往高估一级（保守分流）。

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
  packs: []                            # 本任务实际用到的能力包（取自 project-profile.yml 的 stacks）
  profile: ok | missing                # 画像是否存在；missing 时仅内核可用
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
> android 能力包的等价物：`android-requirements` 产出 `specs/<feature>/`；内核的等价物：`openspec` 产出 `openspec/<feature>/`。

## 7. 分流示例

| 任务 | mode | risk | open_spec | verification | roles / skills |
| --- | --- | --- | --- | --- | --- |
| 把登录按钮文字从「登录」改成「立即登录」 | simple | low | not_needed | basic | 开发（直接执行） |
| 登录失败后允许重试 3 次 | normal | medium | optional | standard | 产品 + 开发（`requirement-analysis` + `implementation` + `testing`） |
| 给 Android App 增加图片缓存 | normal | medium | recommended | standard | 产品 + 架构 + 开发 + 测试 |
| 把现有支付架构迁移到新的 Payment Domain | complex | high | required | strict | 全七角色（`android-orchestrator`） |
| 解决 Android 16 KB page alignment warning | complex | high | required | strict | 架构 + 开发 + 测试 + 性能（ELF / 多 ABI 验证） |
| 修一个偶发 crash（有 stacktrace） | normal | medium | not_needed | standard | 开发（`debug` / `android-bugfix`，须复现 + 回归测试） |

## 8. 硬约束

- **不确定就往高一级分流**，但不得"一切皆 Complex"制造 ceremony。
- 分流结论必须写出 `reason`，引用命中的维度，不得只给结论。
- 需求歧义时，**优先检查 repository**；repository 能回答的不要问用户（见 `.ai/references/prompt-templates.md`）。
- 任何车道都不得省略验证；`strict` 车道不得省略 Test sign-off / Security / Performance 门禁。
- 命中 `AGENTS.md` stop condition（新 public API、跨 feature 依赖、`:core:*` 下沉、schema/route/DI 变更）时，无论哪条车道一律上报人类。

## 相关文件

- `.ai/references/verification-standard.md` — 三级验证与证据层级、DoD。
- `.ai/references/anti-patterns.md` — 反模式与人工审批清单。
- `.ai/references/prompt-templates.md` — 可复制的 Router / 标准 / 复杂任务 prompt。
- `.ai/references/orchestration-contract.md` — Complex 车道的 brief / deliverable / role_signoff 契约。
- `.agent/skills-generic/task-router/SKILL.md` — 本规范的可触发技能形态。
- `AGENTS.md` — 角色模型、硬约束与 stop condition。
