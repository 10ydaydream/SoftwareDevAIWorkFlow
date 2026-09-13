---
name: task-router
description: Use at the start of any task to classify it as Simple / Normal / Complex, pick required roles and skills, decide whether a durable spec (OpenSpec) is needed, and set the verification level (Basic / Standard / Strict). Prevents both over-ceremony on trivial tasks and under-verification on risky ones.
role: orchestrator
---

# Task Router 任务分流（通用）

任何任务的**第一道决策**：判断"该用多强的工程流程"，而不是"要不要用 AI"。适用于任意语言 / 框架的项目。

## 何时使用

- 每次接到任务时，只要还不能确定"要不要走完整流程"，就先跑本技能。
- 任务看起来中等偏上、或需求偏模糊、或涉及跨模块 / 高风险时。
- Simple 任务（改文案、修 typo）可直接跳过，但若一时判断不了，跑一遍更省事。

## 工作流

0. **读项目画像**：读仓库根 `project-profile.yml`，得到启用的 `stacks`（＝本次可用的能力包白名单）。内核技能（`.agent/skills-generic/`）始终可用；**未启用的 pack 不要加载**。画像缺失时按"仅内核"处理，并在结论标注 `profile: missing`，提示人类补画像或运行 `.ai/scripts/detect_stack.py`。内核 / pack 边界判据见 `.ai/references/packs.md`。
1. **评估维度**：Scope、Ambiguity、Architecture Impact、Risk、Reversibility、Test Complexity、Domain Complexity、Cross-module、Dependency Impact、Long-running。不确定的**往高一级估**。
2. **定车道**：Simple / Normal / Complex（判据见 `.ai/references/task-router.md` 第 3 节）。
3. **定 OpenSpec**：Not Needed / Optional / Required（判据见第 6 节，避免"一切皆 OpenSpec"）。
4. **定验证级别**：Basic / Standard / Strict（对应 `.ai/references/verification-standard.md`）。
5. **定角色与技能**：
   - 内核技能（任意项目）：`.agent/skills-generic/`。
   - 画像 `stacks` 含 `android` → 七类角色与 `.agent/skills/*`。
   - 其它能力包 → 该栈的 `pack_dirs` 或 `.agent/skills-<stack>/*`。
6. **输出 Router 契约**（YAML），再进入对应车道执行。

## 输出

按 `.ai/references/task-router.md` 第 5 节的 `task_router` YAML 契约输出：

```yaml
task_router:
  mode: simple | normal | complex
  risk: low | medium | high
  ambiguity: low | medium | high
  architecture_impact: none | low | high
  open_spec: not_needed | optional | required
  verification_level: basic | standard | strict
  packs: []                 # 本任务用到的能力包（取自 project-profile.yml）
  profile: ok | missing     # 画像缺失时仅内核可用
  roles: []
  required_skills: []
  recommended_workflow: "..."
  reason: "..."
  open_questions: []
```

并附一份简短 implementation plan（Simple 可省略）。

## 硬约束

- 分流结论必须写出 `reason`，引用命中的维度；不得只给结论。
- **不要"一切皆 Complex"**：Simple 任务强行走完整流程是反模式（Too much ceremony）。
- **不要"一切皆 Simple"**：任何车道都不得省略验证；`strict` 车道不得省略 Test sign-off / Security / Performance 门禁。
- 需求歧义时**优先检查 repository**，repository 能回答的不要问用户。
- 命中项目 stop condition（新 public API、跨 feature 依赖、`:core:*` / 共享层下沉、schema / route / DI 变更）一律上报人类。
- **只加载 `stacks` 内已启用的 pack**；任务需要未声明的栈时先上报人类改画像，不要临时跨界加载。

## 相关技能

- `requirement-analysis` — 歧义时先澄清需求。
- `openspec` — `open_spec: required` 时固化规格。
- `task-breakdown` — Complex 车道拆分任务。
- `implementation` / `testing` / `review` — 各车道执行阶段。
- `.ai/references/packs.md` — 内核 / 能力包边界与新增 pack 的步骤。
- Android 项目（`stacks` 含 `android`）Complex 车道改用：`.agent/skills/android-orchestrator/SKILL.md`（主 agent）。
