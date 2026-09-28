# AIWorkflow 架构决策记录：引入 Task Router 与风险驱动工作流（已落地）

> 本文是 AIWorkflow 的**架构决策记录（ADR）**，记录将外部文档《AI-Agent 软件工程工作流》(v1.1.0) 与《AI-Agent 软件工程工作流落地教程》(v1.1.0) 的优势点整合进本仓库的**差异对比**与**决策**。
> 对比依据：实测通读了两份外部文档全文，与 AIWorkflow 的 `AGENTS.md`、`.ai/rules/*`、`.ai/references/*`、`.ai/skills/packs/android/*`、`.ai/skills/kernel/*`、`.ai/scripts/gen_bridges.py`、`README.md`、`.ai/docs/使用教程.md`。
> 落地状态：已落地至 `.ai/references/{task-router,verification-standard,anti-patterns,handoff-template,prompt-templates}.md`、`.ai/skills/kernel/task-router/`、`.workbuddy/skills/task-router/`、`AGENTS.md`、`.ai/scripts/gen_bridges.py`（并重跑刷新桥接）、`README.md`、`.ai/docs/使用教程.md`。

---

## 0. 一句话结论

AIWorkflow 的**复杂任务能力（七角色编排、规格驱动、门禁、多工具桥接）已经很强**，但缺一层**入口分流**：所有任务默认走同一套重流程，缺少"该用多强的流程"的判据与风险分级。本次整合把外部文档的核心增量——**Task Router 分流 + 风险驱动验证 + 证据纪律 + 反模式护栏 + 交接工件**——补进来，形成 **Task Router → 七角色编排 → 验证门禁** 的完整链路，且不破坏既有结构。

---

## 1. 差异对比（外部文档 vs AIWorkflow）

图例：✅ 已有且成熟 · ➕ 本次补入 · 🔶 部分覆盖（本次增强）

| 能力维度 | 外部文档 | AIWorkflow 原有 | 处置 |
| --- | --- | --- | --- |
| **任务复杂度分流（Simple/Normal/Complex）** | ✅ 核心机制，含决策算法与 Router prompt | ❌ 仅"大任务走 orchestrator"，无分流判据 | ➕ `task-router.md` + 通用技能 |
| **风险驱动验证分级（Basic/Standard/Strict）** | ✅ 三级验证 + Risk-driven Testing | 🔶 有门禁，无按风险定验证级别的标准 | ➕ `verification-standard.md` |
| **Evidence Hierarchy（证据优先级）** | ✅ `Reasoning ≠ Evidence`、六级证据 | 🔶 要求"验证证据"，无层级与降级声明规则 | ➕ `verification-standard.md` + `AGENTS.md` |
| **Definition of Done 清单** | ✅ 9 项统一 DoD | 🔶 有 self-review/pr-review，无统一 DoD | ➕ `verification-standard.md` |
| **统一汇报模板** | ✅ Summary/Changed/Tests/Evidence/Risks | 🔶 有 report 结构，散落各处 | ➕ `verification-standard.md` 汇总 |
| **反模式清单** | ✅ 5 类反模式 + 对策 | ❌ 无 | ➕ `anti-patterns.md` |
| **Human-in-the-loop 审批清单** | ✅ 7 类运行环境操作 | 🔶 有 stop condition（仅代码结构层） | ➕ `anti-patterns.md`（环境层，与 stop condition 互补） |
| **最小变更 / Brownfield archaeology** | ✅ 明确原则与考古概念 | 🔶 有"Prefer Existing Patterns" | 🔶 写进 `anti-patterns.md` 与 `AGENTS.md` |
| **Handoff 交接工件** | ✅ Handoff.md 模板 | 🔶 有 orchestration report（面向已完成） | ➕ `handoff-template.md`（面向未完成） |
| **可复制 Prompt 模板** | ✅ Router/Standard/Complex/Bugfix | 🔶 有 `common.prompt.md`，无 Router 模板 | ➕ `prompt-templates.md` |
| **OpenSpec 使用时机判据** | ✅ 何时用/何时不用 | 🔶 有 openspec 技能，无"何时不要用" | ➕ `task-router.md` 第 6 节 |
| **One-page 速查卡** | ✅ Cheat Sheet | ❌ 无 | ➕ `.ai/docs/使用教程.md` 附录 A |
| **Progressive Disclosure** | ✅ 明确 | ✅ 已提"按需加载" | 一致，无需改动 |
| 七角色模型与权威 | ⚪ 无 | ✅ 强 | 保留 |
| 规格驱动 specs/ + EARS | 🔶 OpenSpec 泛化 | ✅ 强（`android-requirements`） | 保留 |
| 子任务契约（brief/deliverable/role_signoff） | ⚪ 无 | ✅ 强 | 保留 |
| 三道门禁（Test/Security/Performance） | 🔶 泛化提及 | ✅ 强，带否决权 | 保留 |
| 多工具桥接（脚本生成） | ⚪ 无 | ✅ 强 | 保留 |
| PBF 分包强制约束 | ⚪ 无 | ✅ 强 | 保留 |
| 知识沉淀 + last verified | 🔶 "Learn" 阶段 | ✅ 强，带门禁 | 保留 |
| 通用层 / Android 层双轨 | ⚪ 无 | ✅ 强 | 保留 |
| 两轮式 TBD 补全 | ⚪ 无 | ✅ 强 | 保留 |

**结论**：外部文档的优势集中在**"入口分流 + 验证纪律 + 护栏"**这一段，正是 AIWorkflow 的空白区；AIWorkflow 的优势集中在**"复杂任务编排 + 工程约束 + 跨工具落地"**，不应被外部文档替代。

---

## 2. 决策

把外部文档的优势**作为 AIWorkflow 的前置层与护栏层**接入，而非替换既有结构：

1. **前置层（入口分流）**：新增 `task-router`，动手前先定车道与验证级别；Simple/Normal 不再误入重流程，Complex 明确交给 `android-orchestrator`。
2. **护栏层（验证与纪律）**：新增三级验证、证据层级、DoD、反模式、人工审批、交接工件。
3. **复用层**：`open_spec` 判据直接复用既有 `android-requirements` / `openspec`，不新造规格体系。
4. **一致性**：新技能走既有"真源 + 薄壳 + 脚本桥接"机制，计数与索引同步刷新。

### 为什么不做的事

- **不引入 Superpowers / Matt Skills 作为独立体系**：AIWorkflow 的七角色 + 编排层已覆盖其职能（grill-me → `requirement-analysis`；diagnose → `android-bugfix`/`debug`；to-spec → `openspec`；code-review → `review`/`pr-review.md`）。再引入一套会造成双轨与 context 冲突（正是外部文档自己列的 Anti-pattern 4）。
- **不做"一切皆 OpenSpec"**：外部文档明确不建议，本次只把判据写清楚。
- **不改既有技能层与门禁**：避免破坏已落地的编排契约与跨工具桥接。

---

## 3. 落地映射

| 外部文档组件 | AIWorkflow 落点 |
| --- | --- |
| Task Router（维度 / 三级 / 算法 / 输出） | `.ai/references/task-router.md`、`.ai/skills/kernel/task-router/SKILL.md` |
| Router 输出 schema | `task_router` YAML（`task-router.md` 第 5 节） |
| 三级验证 / Risk-driven Testing | `.ai/references/verification-standard.md` 第 1-2 节 |
| Evidence Hierarchy | 同上第 3 节 + `AGENTS.md` 硬约束「证据纪律」 |
| Definition of Done | 同上第 4 节 |
| 统一汇报模板 | 同上第 5 节 |
| Handoff | `.ai/references/handoff-template.md` |
| 反模式 / 最小变更 / Brownfield | `.ai/references/anti-patterns.md` |
| Human-in-the-loop 审批 | `anti-patterns.md` 第 3 节 + `AGENTS.md` 硬约束「人工审批门禁」 |
| Prompt 模板 | `.ai/references/prompt-templates.md` |
| OpenSpec 用不用 | `task-router.md` 第 6 节 |
| One-page 速查卡 | `.ai/docs/使用教程.md` 附录 A（分流决策 / 完成判定 / 四条纪律 / 常用命令 / 文件索引） |
| 分流 → 既有流程的接线 | `AGENTS.md`「任务分流」章、`.ai/docs/使用教程.md` 第 6 节相位表 `-1` 行与第 15 节（15.1–15.13 完整实操） |

---

## 4. 后果与后续

**正面**：简单任务不再被过度流程化；复杂任务明确升到 Strict 验证；完成判定有了统一 DoD 与证据纪律；运行环境层的高危操作有了审批清单。

**代价**：`.ai/references/` 增加 5 个文件、通用技能 9 → 10（薄壳 22 → 23、Claude 命令 22 → 23、Cursor 规则 22 → 24）；文档计数与索引已同步刷新。

**后续建议**：在真实项目上跑几次 Router，按踩坑补充维度权重；若发现某类任务反复判错车道，再回来调 `task-router.md` 而非新增流程层。
