# 内核与能力包 / Kernel & Packs

本文件定义 AIWorkflow 的**全栈扩展方式**：不是按项目类型分叉出 N 份模板，而是**一份内核 + 若干能力包 + 每个项目一份薄画像**，按项目声明的技术栈**条件加载**。

对应工件：

| 工件 | 作用 |
| --- | --- |
| `project-profile.yml` | 项目画像：声明本项目启用哪些技术栈（即加载哪些 pack） |
| `model-profile.yml` | 模型能力档案：声明执行者（工具 + 模型 + harness）的六轴评级、探测证据与 incidents |
| `.ai/model-catalog.yml` | 外部榜单先验目录（由 `.ai/scripts/model_sync.py` 按 7 天周期生成） |
| `.ai/scripts/detect_stack.py` | 探测技术栈信号，产出画像建议（人类确认后写回） |
| `.agent/skills-generic/` | 内核技能真源（全栈共享） |
| `.agent/skills-<stack>/` | 能力包技能真源（按栈隔离；Android 沿用历史目录 `.agent/skills/`） |
| `gen_bridges.py` | 按画像把「内核 + 启用的 pack」桥接到各工具 |

---

## 1. 为什么是组合式，而不是按项目类型分叉

分叉的代价是**变更传播**：内核里任何一条规则（如 Task Router 的三车道、验证的证据层级）改动后，需要同步 N 份副本；漏一份就产生**规则漂移**——同一团队不同项目对"什么算做完"的判断不一致。这与"一处维护"原则直接冲突。

组合式的收益是**单点变更**：改内核一次，全部项目下次执行即生效；新增技术栈只需补一个**只含该栈差异**的 pack，不必重建整套流程。

> 只有当"某栈的规则量大到内核被淹没""团队/许可证边界不同""发布节奏差异极大"三者至少成立一项时，才值得分叉成独立仓库。当前规模远未到。

---

## 2. 唯一判据：进内核还是进 pack

> **能被 ≥2 个技术栈用到、且与框架/语言无关 → 进内核。只服务一个栈 → 进 pack。**

边界容易放错的项，按下表处理：

| 项 | 归属 | 理由 |
| --- | --- | --- |
| Task Router / 验证标准 / DoD / 证据层级 | 内核 | 与栈无关 |
| 反模式 / 人工审批清单 / Handoff / Prompt 模板 | 内核 | 与栈无关 |
| 角色模型（七类角色、协作链、签收） | 内核 | 与栈无关 |
| 编排契约（brief / deliverable / role_signoff） | 内核 | 与栈无关 |
| "有哪些门禁"（Test / Security / Performance） | 内核 | 门禁**类型**是通用的 |
| 能力轴 / 监督级别 / 棘轮规则（`model-capability.md`） | 内核 | 与栈无关 |
| "本栈的校准任务样例"（探测某个模型在本栈是否可信） | **pack** | 探测题目必须用本栈的真实坑 |
| "某门禁在本栈怎么执行" | **pack** | Android 的 Security 是 `@Keep`/密钥；后端的 Security 是注入/鉴权/CVE |
| 需求→规格→拆分→实现→测试→评审→发布→沉淀 | 内核 | 通用技能链 |
| PBF 分层**概念**（按功能而非按层分包） | 内核可提 | 概念跨栈成立 |
| PBF 的**具体规则**（`internal` 可见性、`:core:*` 下沉、Kotlin 目录骨架） | **pack(android)** | 细节绑定 Android |
| 混淆 / `@Keep` / R8 | **pack(android)** | 平台特性 |
| ABI / ELF / 16KB 对齐 / NDK 矩阵 | **pack(native)** | 平台特性 |
| DB 迁移 / 事务边界 / 幂等 | **pack(backend)** | 栈特性 |
| a11y / i18n / bundle 预算 | **pack(web)** | 栈特性 |
| CI trigger / 环境 / 凭据 / 产物 / dry-run | **pack(cicd)** | 流水线特性 |

**反例（禁止）**：把"两个栈都能用"的东西长期留在 pack 里（会造成重复实现），或把"只有一个栈在用"的东西塞进内核（会把内核变成垃圾桶，与本仓库禁止 `utils`/`common`/`helper` 的原则同源）。

---

## 3. 内核清单

内核 = **规则层 + 参考层 + 技能层（generic）**：

| 层 | 内容 |
| --- | --- |
| 规则层 | `AGENTS.md` 的角色/工作流/硬约束；`.ai/rules/common-rules.md` |
| 参考层 | `.ai/references/`：task-router、model-capability、verification-standard、anti-patterns、handoff-template、prompt-templates、orchestration-contract、tool-compatibility、本文件 |
| 技能层 | `.agent/skills-generic/`：task-router、requirement-analysis、openspec、task-breakdown、implementation、testing、review、debug、release、learning |
| 清单 | `.ai/checklists/` |

---

## 4. 能力包清单

每个 pack 只写"**该栈专属的判据 + 门禁执行方式 + 事实模板**"，不重复内核内容。

| pack | 目录 | 应包含 |
| --- | --- | --- |
| **android**（已有，13 技能） | `.agent/skills/` | PBF 分包细则、Kotlin/Compose 约束、混淆 `@Keep`、模块边界、UI/数据/网络分层、需求(EARS)/验收/E2E、发布构建、安全与隐私、性能与启动 |
| **web**（下一个优先） | `.agent/skills-web/` | 组件边界、状态管理、a11y、i18n、bundle/性能预算、E2E（Playwright） |
| **backend** | `.agent/skills-backend/` | API 契约与版本化、幂等与重试、事务与并发边界、DB 迁移门禁（向前兼容 + 回滚脚本）、契约测试、可观测性 |
| **native** | `.agent/skills-native/` | ABI/ELF/16KB 对齐、符号可见性与 SONAME、崩溃符号化、NDK/CMake 版本矩阵 |
| **cicd** | `.agent/skills-cicd/` | trigger 条件、环境变量、凭据、target job、dry-run、日志验证、产物与回滚 |

> **不要一次把 5 个 pack 都写出来**。pack 应随真实项目增量补齐，否则就是"为以后可能复用而提前抽象"——正是本仓库 Rule of Three 反对的。没有真实项目时，只保留约定与判据（本文件），不建空目录。

---

## 5. 目录与命名约定

```text
.agent/
├── skills-generic/          # 内核技能真源（全栈共享）
├── skills/                  # android 能力包（历史目录名，保持零迁移）
├── skills-web/              # 按约定新增：.agent/skills-<stack>/
├── skills-backend/          # 同上
└── ...
```

- **新增 pack 一律用 `.agent/skills-<stack>/`**，可被脚本按约定自动发现，无需在画像里逐项登记。
- 历史目录 `.agent/skills/` 是唯一的例外，其映射写在画像的 `pack_dirs` 里。
- **不改名 `.agent/skills/` → `.agent/skills-android/`**：改名会牵动 README / 使用教程 / 桥接脚本 / 薄壳 / ADR 的大量路径引用，收益与风险不成比例；用画像映射即可达到同样效果。
- pack 内技能沿用既有 `SKILL.md` 形态（frontmatter 至少含 `name`、`description`、`role`），桥接脚本按 frontmatter 读取，无需额外清单文件。

---

## 6. 项目画像 `project-profile.yml`

放在**项目仓库根**（与 `AGENTS.md` 平级），随项目版本管理。

```yaml
profile_version: 1

# 本项目启用的技术栈：内核始终加载，这里只声明需要哪些 pack
stacks: [android]

# 内核位置（通常不用改）
kernel_skills_dir: .agent/skills-generic

# pack 目录映射：仅登记"不符合 .agent/skills-<stack>/ 约定"的历史目录
pack_dirs:
  android: .agent/skills

# 画像校准时间（含事实变化后必须更新）
last_verified: 2026-09-13
```

字段说明：

| 字段 | 必填 | 说明 |
| --- | --- | --- |
| `profile_version` | 是 | 当前为 `1`，格式变更时递增 |
| `stacks` | 是 | 启用的 pack 列表；多栈项目（如 Android + 后端）写 `[android, backend]` |
| `kernel_skills_dir` | 否 | 默认 `.agent/skills-generic` |
| `pack_dirs` | 否 | 仅用于登记历史/不规则目录名；按约定命名的 pack 无需登记 |
| `last_verified` | 是 | 与知识沉淀门禁一致，事实变化后必须更新 |

> 只支持**最小 YAML 子集**（顶层键值、行内列表 `[a, b]`、一层嵌套映射），以便脚本在不引入依赖的前提下解析。不要使用锚点、多行字符串、深层嵌套。

---

## 7. 加载机制：怎么让"条件加载"真的生效

**关键原则：不靠 AI 自觉判断"这个项目是什么类型"** —— 那一定会出错（漏加载或全加载）。用「显式声明 + 脚本校验 + 文件类型限定」三重保障：

1. **显式声明**：项目画像 `stacks` 是唯一开关。Task Router 的第一步就是读它（见 `.ai/references/task-router.md` 第 0 步），只加载 `stacks` 内的 pack 技能。
2. **脚本校验**：`gen_bridges.py` 只按 `stacks` 生成桥接文件——未启用的 pack 根本不会出现在任何工具里，从物理上杜绝"多加载"。
3. **文件类型限定**：各工具桥接自带触发域（如 Cursor `.mdc` 的 `globs` 用 `**/*.kt,**/*.kts` 只挂在 Kotlin 文件上）。即便生成，也只在相关文件上生效——这是**最省力的等效条件加载**，无需运行时判断。

---

## 8. 新增一个 pack 的步骤

以 `skills-web` 为例：

1. **判据自检**：确认要写的内容"只服务 web 栈"（否则应进内核）。
2. **建目录**：`.agent/skills-web/<skill-name>/SKILL.md`，frontmatter 含 `name` / `description` / `role`。
3. **只写差异**：pack 技能写"web 专属判据 + 门禁执行方式 + 事实模板"，不要复述内核的技能链。
4. **挂画像**：在目标项目 `project-profile.yml` 的 `stacks` 加入 `web`。
5. **刷桥接**：重跑 `.ai/scripts/gen_bridges.py`（会自动发现 `.agent/skills-web/`）。
6. **补薄壳**：如需在 WorkBuddy 触发，在 `.workbuddy/skills/` 加同名薄壳（指向 `.agent/skills-web/`）。
7. **同步索引**：更新 `README.md` / `使用教程.md` 的目录树、计数与技能链。
8. **留痕**：在 `docs/proposals/` 记录该 pack 的边界决策，并在 README 的"架构决策记录"登记。

---

## 9. 四个坑

| 坑 | 后果 | 规避 |
| --- | --- | --- |
| **pack 之间互相依赖** | 多栈项目的组合爆炸（A 依赖 B 依赖 C），无法独立启用 | pack **只能依赖内核**，禁止 pack→pack 依赖 |
| **内核被侵蚀** | "两个栈都能用"的东西不断流入，内核变成 `utils` | 用第 2 节的唯一判据，>1 栈且框架无关才进内核 |
| **门禁只定义不落地** | 内核说"有 Security 门禁"，但没有任何栈给出执行方式 → 门禁形同虚设 | 内核定义门禁**类型**，每个 pack **必须**给出该类门禁在本栈的执行清单 |
| **提前建空 pack** | 违反 Rule of Three，维护成本 > 收益 | pack 随真实项目增量补齐；没有项目时只保留约定与判据 |

---

## 10. 什么时候才该分叉独立仓库

满足以下**任一**条件时，才考虑把某栈拆成独立仓库：

- 该栈规则量大到内核被淹没（经验阈值：单栈技能 > 30 个，或该栈规则占总体积 > 70%）。
- 团队、许可证或安全边界不同（如对外开源的 SDK 与内部业务代码）。
- 发布节奏差异极大（一个每周发版、一个季度发版），共享仓库的分支策略无法兼顾。

否则：**共享单源 + 画像声明** 是成本最低、漂移最小的方案。

## 相关文件

- `.ai/references/task-router.md` — 第 0 步读画像并选 pack。
- `.ai/scripts/detect_stack.py` — 探测技术栈，产出画像建议。
- `.ai/scripts/gen_bridges.py` — 按画像生成桥接。
- `.ai/references/tool-compatibility.md` — 各工具的桥接与触发域。
- `.ai/references/orchestration-contract.md` — pack 内技能子任务的返回契约。
