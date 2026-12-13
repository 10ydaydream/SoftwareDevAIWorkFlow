# AIWorkflow 架构决策记录：全栈扩展采用「内核 + 能力包」组合式（已落地）

> 本文是 AIWorkflow 的**架构决策记录（ADR）**，记录"把 AIWorkflow 扩展成覆盖多技术栈（全栈）的工作流"这一决策的选项对比、结论与落地映射。
> 背景：Task Router 与验证纪律落地后，AIWorkflow 已具备跨栈的内核；下一步是让它能服务 Android 之外的栈。
> 落地状态：已落地至 `.ai/project/project-profile.yml`、`.ai/references/packs.md`、`.ai/scripts/detect_stack.py`、`.ai/scripts/gen_bridges.py`（改为按画像条件生成 + 剪除残留）、`.ai/references/task-router.md`（新增第 0 步）、`.ai/skills/kernel/task-router/SKILL.md`、`AGENTS.md`、`README.md`、`.ai/docs/使用教程.md` 第 17 节。

---

## 0. 一句话结论

扩展方式确定为 **「1 内核 + N 能力包 + 每项目一份薄画像」的组合式**，**不采用**"按项目类型分叉成 N 份模板"。核心判据一句话：**能被 ≥2 个技术栈用到且与框架无关 → 进内核；只服务一个栈 → 做能力包。**

---

## 1. 问题：两种扩展方式

| | 方案 A：按项目类型分叉 | 方案 B：内核 + 能力包（选定） |
| --- | --- | --- |
| 形态 | Android 副本 / 后端副本 / Web 副本…各自完整 | 一份内核，各栈差异做成 pack |
| 改一次内核规则 | 要同步 N 份，漏一份即漂移 | 改一次，全部项目下次即生效 |
| 新增技术栈 | 复制整套 + 删掉无关部分 | 只写该栈差异（通常 3-6 个技能） |
| 多栈项目（Android + 后端） | 无解（不知道该用哪份副本） | `stacks: [android, backend]` 即可 |
| 跨栈不变的东西被复制 | 是（Task Router / 验证标准 / DoD / 门禁…） | 否（都在内核） |

**否决方案 A 的理由**：被复制的恰恰是"已经稳定、且与栈无关"的那部分（Task Router、验证标准、DoD、反模式、编排契约），而真正因栈而异的只是"栈专属判据 + 门禁执行方式 + 事实模板"——体积远小于内核。复制大块、差异小块，是典型的把维护成本放大 N 倍的做法。

---

## 2. 决策

### 2.1 三层

| 层 | 内容 | 加载策略 |
| --- | --- | --- |
| **内核 Kernel** | `.ai/rules/`、`.ai/references/`、`.ai/skills/kernel/`、`AGENTS.md`、`.ai/checklists/` | 始终加载 |
| **能力包 Packs** | `.ai/skills/packs/android/`（android）、`.ai/skills/packs/<stack>/` | 仅加载 `.ai/project/project-profile.yml` 的 `stacks` 中声明的 |
| **项目画像 Profile** | `.ai/project/project-profile.yml` + `AGENTS.md` Project Overlay + `.ai/references/` 项目事实 | 每个项目一份，薄 |

> 注意区分：**"每个项目需要不同的文件"这部分是对的**（画像与项目事实天然每项目一份），但它**不是**"模板按类型分叉"——模板本身保持单源。

### 2.2 边界判据（唯一）

> 能被 ≥2 个技术栈用到、且与框架 / 语言无关 → 内核。只服务一个栈 → pack。

容易放错的典型项：

| 项 | 归属 | 理由 |
| --- | --- | --- |
| 门禁**类型**（Test / Security / Performance） | 内核 | 类型通用 |
| 门禁**在某栈怎么执行** | pack | Android 是 `@Keep`/密钥；后端是注入/鉴权/CVE |
| PBF 分层**概念** | 内核可提 | 跨栈成立 |
| PBF **具体规则**（`internal`、`:core:*`） | pack(android) | 细节绑定 Android |

### 2.3 加载机制（三重保障）

不靠 AI 自觉判断项目类型（一定会漏加载或全加载），改为：

1. **显式声明**：`.ai/project/project-profile.yml` 的 `stacks` 是唯一开关，Task Router 第 0 步先读它。
2. **脚本剪枝**：`gen_bridges.py` 只按 `stacks` 生成桥接，并**剪除**已停用 pack 的残留桥接。
3. **文件类型限定**：各桥接自带触发域（Cursor `.mdc` 的 `globs`），即便生成也只在相关文件上生效。

### 2.4 未采纳的做法及理由

| 做法 | 否决理由 |
| --- | --- |
| 把 `.ai/skills/packs/android/` 改名为 `.ai/skills/packs/android/` | 语义更整齐，但会牵动 README / 教程 / 桥接脚本 / 薄壳 / ADR 的大量路径引用；用画像 `pack_dirs` 映射可零成本达到同样效果 |
| 一次把 web / backend / native / cicd 四个 pack 都写出来 | 违反 Rule of Three（不为"以后可能复用"提前抽象）；pack 应随真实项目增量补齐 |
| 把"两个栈都能用"的东西先放 pack、以后再说 | 会造成重复实现并侵蚀内核边界 |
| 在画像里预先登记所有未来 pack | 属于提前抽象；按 `.ai/skills/packs/<stack>/` 约定自动发现即可 |

---

## 3. 落地映射

| 工件 | 作用 |
| --- | --- |
| `.ai/project/project-profile.yml` | 项目画像：`stacks` / `kernel_skills_dir` / `pack_dirs` / `last_verified` |
| `.ai/references/packs.md` | 边界判据、内核与 pack 清单、目录约定、画像 schema、加载机制、四个坑、新增 pack 步骤、何时分叉 |
| `.ai/scripts/detect_stack.py` | 探测技术栈（强信号定 `stacks`，弱信号只出 `candidates`），只读、不写画像 |
| `.ai/scripts/gen_bridges.py` | 改为按画像条件生成；新增 `.ai/bridges-manifest.json` 记录并剪除残留桥接 |
| `.ai/references/task-router.md` | 新增「第 0 步：读项目画像，确定加载哪些能力包」；`task_router` 增加 `packs` / `profile` 字段 |
| `.ai/skills/kernel/task-router/SKILL.md` | 工作流第 0 步 + 硬约束"只加载已启用 pack" |
| `AGENTS.md` | 新增「加载范围：内核 + 已启用的能力包」章 + 扩展纪律硬约束 |
| `README.md` / `.ai/docs/使用教程.md` | 新增「全栈扩展：内核 + 能力包」章 / 第 17 节（含实测输出与新增 pack 八步） |
| `.gitignore` | 忽略 `.ai/bridges-manifest.json`（构建产物） |

---

## 4. 验证证据

在本仓库与一份临时副本上实测（非推理，均有命令输出）：

1. **探测**：对真实的模块化 Android 项目执行 `detect_stack.py`，正确输出 `detected:android,native` 及 5 条去重证据（`settings.gradle.kts`、`AndroidManifest.xml`、`CMakeLists.txt`、`cpp` 目录、`jniLibs`）；三方 vendored 源码（OpenCV 头文件）与模板机制目录（`.ai/`、`.agent/`）已被排除，不再污染证据。
2. **模板仓库自身**：输出 `detected:unknown`（正确——它是文档/模板仓库，首个版本曾把它误判为 `backend`，已修）。
3. **条件加载**：`stacks: [android]` → 生成 50 个桥接；改为 `stacks: [web]` 并放入两个 web 技能 → 生成 28 个，`agents.toml` 中 android agent 全部消失、web agent 出现。
4. **残留剪枝**：切栈后自动剪除 26 个 android 桥接文件（13 Claude 命令 + 13 Cursor 规则），`.cursor/rules/android-ai-agent.mdc` 这一手工文件完好保留。
5. **幂等性**：相同画像连续两次执行，第二次不产生任何剪除动作。
6. **回归**：生成器重写后，`stacks: [android]` 下产出与重写前完全一致（24 Cursor 规则 + 23 Claude 命令 + `agents.toml` + `.windsurfrules` + `.aider.conf.yml`）。

---

## 5. 后果与后续

**正面**：新增技术栈的成本从"复制整套流程"降为"写一个只含差异的 pack"；多栈项目可直接声明组合；未启用 pack 的桥接在物理上不存在，杜绝误加载。

**代价**：新增两个坐标（`.ai/project/project-profile.yml`、`.ai/bridges-manifest.json`）与一次脚本复杂度提升；画像的 `last_verified` 纳入知识沉淀门禁。

**下一个 pack**：`skills-web`（组件边界、状态管理、a11y、i18n、bundle 预算、Playwright E2E）——按第 17.5 节的九步落地，落地时应同步本文件的"下一个 pack"与 README 计数。

**后续建议**：先在有真实 Web 项目时再写 `skills-web`，不要提前建空目录；若发现 `detect_stack.py` 对某类项目反复判错，优先调强信号表而不是加流程层。
