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

0. **读项目画像**：读 `.ai/project/project-profile.yml`，得到两个开关：
   - `stacks`（＝本次可用的能力包白名单）。内核技能（`.ai/skills/kernel/`）始终可用；**未启用的 pack 不要加载**。
   - `tools`（＝本项目实际使用的 AI 工具白名单）。未列入的工具**其桥接文件不应存在**，也不要为它临时创建配置；若发现磁盘上有未列入工具的桥接目录，说明画像与事实不符，上报人类并提示重跑 `.ai/scripts/gen_bridges.py`。
   画像缺失时按"仅内核 + 不假设任何工具"处理，并在结论标注 `profile: missing`，提示人类补画像或运行 `.ai/scripts/detect_stack.py`。内核 / pack 边界判据见 `.ai/references/packs.md`。
0b. **读能力档案定监督级别**：读 `.ai/project/model-profile.yml`（必要时 `.ai/model-catalog.yml` 外部先验），定 `stressed_axes` → 取各轴评级 → `trust = min(...)` → 查矩阵得 `oversight`，再施加硬地板。口径见 `.ai/references/model-capability.md`。**不得自评能力**：评级只能来自 `probe` / `declaration` / 外部先验。
0c. **字段完整性检查（目标准入）**：按 `.ai/references/goal-brief.md` 检查任务描述。必填集随预估车道走——Simple = `目标 + 边界`；Normal = 再加 `现状 + 验收`；Complex = 全部七项。
   - `边界` 或 `验收` 缺失 → `ambiguity` 不得低于 `medium`；`边界` 完全缺失 → 不得判为 Simple。
   - **先自查再问人**：`现状` / 现有实现 / 调用链这类信息能从 repository 读出来的自己读，不要拿去问。只有 `边界`、`验收`、`停止点` 问人才有价值。
   - 追问不超过 3 个问题，禁止用假设补齐未知项。
1. **评估维度**：Scope、Ambiguity、Architecture Impact、Risk、Reversibility、Test Complexity、Domain Complexity、Cross-module、Dependency Impact、Long-running。不确定的**往高一级估**。
2. **定车道**：Simple / Normal / Complex（判据见 `.ai/references/task-router.md` 第 3 节）。
3. **定 OpenSpec**：Not Needed / Optional / Required（判据见第 6 节，避免"一切皆 OpenSpec"）。
4. **定验证级别**：Basic / Standard / Strict（对应 `.ai/references/verification-standard.md`）。
5. **定角色与技能**：
   - 内核技能（任意项目）：`.ai/skills/kernel/`。
   - 画像 `stacks` 含 `android` → 七类角色与 `.ai/skills/packs/android/*`。
   - 其它能力包 → 该栈的 `pack_dirs` 或 `.ai/skills/packs/<stack>/*`。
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
  packs: []                 # 本任务用到的能力包（取自 .ai/project/project-profile.yml）
  profile: ok | missing     # 画像缺失时仅内核可用
  agent: "..."              # 命中的 .ai/project/model-profile.yml agent 块（未命中写 unregistered）
  trust: high | medium | low
  stressed_axes: []         # 本任务压测的轴；默认全部六条
  oversight: OV0 | OV1 | OV2 | OV3 | OV3+
  human_gates: []           # 需要人工确认的具体节点
  capability_reason: "..."  # 信任与监督级别的依据（引用轴与来源）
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
- **监督级别不得自评**：`trust` 只能来自 `.ai/project/model-profile.yml` 的 `probe` / `declaration`，或 `catalog` 的外部先验；模型自述不属于任何一级。
- **棘轮单向**：监督级别可自动升（命中 incident），降必须有新探测证据 + 人类显式操作。
- **硬地板不可放宽**：人工审批 7 项与 stop condition 至少 OV2，可信度不能解锁不可逆操作。
- **不得为降低监督级别而收窄 `stressed_axes`**；收窄必须给出理由。

## 相关技能

- `requirement-analysis` — 歧义时先澄清需求。
- `openspec` — `open_spec: required` 时固化规格。
- `task-breakdown` — Complex 车道拆分任务。
- `implementation` / `testing` / `review` — 各车道执行阶段。
- `.ai/references/packs.md` — 内核 / 能力包边界与新增 pack 的步骤。
- `.ai/references/model-capability.md` — 六轴能力、监督级别判定与棘轮规则。
- Android 项目（`stacks` 含 `android`）Complex 车道改用：`.ai/skills/packs/android/android-orchestrator/SKILL.md`（主 agent）。
