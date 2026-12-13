# 把工作流收进 `.ai/` 单一复制单元 + 引入工具开关

- 状态：已落地
- 日期：2026-09-28
- 影响面：目录结构（全仓）、`gen_bridges.py`、`detect_stack.py`、`model_sync.py`、两份 profile、`AGENTS.md`、`README.md`、使用教程、`packs.md`、`tool-compatibility.md`

## 1. 问题

原布局把工作流资产分散在多个位置，**复制到新项目时既繁琐又容易漏**：

```text
旧布局（节选）
├── AGENTS.md / CLAUDE.md / GEMINI.md        根级入口 3 个
├── .agent/skills-generic/                   内核技能真源
├── .agent/skills/                           android 能力包（历史目录名）
├── .agent/skills-<stack>/                   新能力包约定
├── .ai/                                     事实参考层 + 脚本 + prompts
├── project-profile.yml, model-profile.yml   画像在仓库根
├── docs/proposals/                          ADR 在仓库根
├── openspec/template/                       规格模板在仓库根
├── AI-Native-Engineering-Workflow.md 等 4 个 方法论文档在仓库根
├── 使用教程.md                              教程在仓库根
└── .cursor/ .claude/ .github/ .workbuddy/ agents.toml .windsurfrules .aider.conf.yml
```

两个具体痛点：

1. **复制清单过长且多为隐藏项**：要分别带上 `.ai/`、`.agent/`、`.workbuddy/`、`.cursor/`、`.github/`、`.claude/`、两份 yml、`docs/`、`openspec/`、5 个根级 md。文档不得不专门写一节"复制清单与隐藏目录提醒"，并特别强调"`.workbuddy/` 是隐藏目录，务必带上"——**一份需要提醒自己别漏的清单，本身就是要被消除的设计缺陷**。
2. **项目根被多工具的配置塞满**：不管项目实际用哪个 AI 工具，`gen_bridges.py` 都会为 Cursor / Claude Code / Codex / Windsurf / Aider / Copilot / Gemini / WorkBuddy 全部生成桥接，项目根固定多出 8 项。

## 2. 决策

### 2.1 `.ai/` 成为唯一复制单元

把**所有非工具强制路径**的工作流资产收进 `.ai/`：

| 旧位置 | 新位置 |
| --- | --- |
| `.agent/skills-generic/` | `.ai/skills/kernel/` |
| `.agent/skills/`（android） | `.ai/skills/packs/android/` |
| `.agent/skills-<stack>/` | `.ai/skills/packs/<stack>/` |
| `project-profile.yml` | `.ai/project/project-profile.yml` |
| `model-profile.yml` | `.ai/project/model-profile.yml` |
| `docs/proposals/` | `.ai/docs/proposals/` |
| `openspec/template/` | `.ai/openspec/template/` |
| `使用教程.md` | `.ai/docs/使用教程.md` |
| `AI-Native-Engineering-Workflow.md` 等 3 个根文档 | `.ai/docs/` |
| `AGENTS.generic-template.md` | `.ai/AGENTS.generic-template.md` |
| `.workbuddy/skills/**`（手写薄壳） | `.ai/bridges/workbuddy/**`（源，脚本复制出去） |
| `.cursor/rules/android-ai-agent.mdc`（手写规则） | `.ai/bridges/cursor/android-ai-agent.mdc`（源） |

结果：**复制一个 `.ai/` + 一个根级 `AGENTS.md` 即完成接入**。`.agent/`、根级 `docs/`、`openspec/` 不再存在。

**唯一留在根的规则文件是 `AGENTS.md`**：它是几乎所有 AI 工具共同约定的入口，必须可在根被读取，不能搬。

### 2.2 手写桥接源进入 `.ai/bridges/`

薄壳的**触发描述是人工打磨过的**（10 个内核技能用中文描述，比真源的英文更利于中文匹配），不能简单地"从真源生成"。因此把这类"措辞即价值"的桥接拆成两层：

- **`.ai/bridges/<tool>/`** = 手写真源（入库、可评审）
- **项目根 `<tool>/`** = 脚本产物（可被剪枝、可被覆盖）

这同时修掉了一个隐性 bug：原先根目录的手写桥接不在 manifest 里，切换画像时**永远不会被清理**，只能靠人记得手删。

### 2.3 画像新增 `tools` 开关

`.ai/project/project-profile.yml` 增加 `tools: [...]`（可用 id：`workbuddy` / `cursor` / `claude` / `codex` / `windsurf` / `aider` / `copilot` / `gemini`）。`gen_bridges.py` 只生成启用工具在启用 pack 上的桥接；缺省（不写该字段）＝全开，保持向后兼容，供模板仓库自身演示。

因为工具配置只能在项目根固定路径生效，"让项目根干净"的手段**不是搬运而是少生成**：

| 画像 | 项目根新增 | 根目录条目（不含 `.gitignore`） |
| --- | --- | --- |
| `tools: [workbuddy]` | `.workbuddy/` | 4：`.ai/`、`.workbuddy/`、`AGENTS.md`、`README.md` |
| `tools: [cursor, claude]` | `.cursor/`、`.claude/`、`CLAUDE.md` | 5 |
| 全部 8 个工具 | 8 项工具产物 | 12 |

### 2.4 顺带退役 `pack_dirs` 的历史特例

新约定 `.ai/skills/packs/<stack>/` 让 android 不再需要一个"历史目录映射"的例外项（旧布局里 `.agent/skills` 是唯一不符合 `.agent/skills-<stack>` 约定的目录，必须在画像里登记）。现在 `pack_dirs` 只剩"目录名不符合约定的 pack"这一真实用途，模板画像里留空 `{}`。

### 2.5 配套改动

- `gen_bridges.py`：路径常量更新；新增工具开关；新增 `CLAUDE.md` / `GEMINI.md` / `.github/copilot-instructions.md` 生成（原先手写且内容写死 android，对非 Android 项目是错的）；新增复制型桥接；剪枝后**自底向上清理空目录**（`.workbuddy/skills/<skill>/` 这类一层层空目录不先删，上层就删不掉）；写文件统一 CRLF（含脚本产出的 `model-catalog.yml`、manifest）。
- `detect_stack.py`：忽略目录去掉已不存在的 `.agent`；`project-profile.yml` 表述改为 `.ai/project/project-profile.yml`。
- `model_sync.py`：`PROFILE_FILE` 指向 `.ai/project/model-profile.yml`；产出 catalog 里对 profile 的引用同步更新。
- `task-router`（内核技能 + 薄壳 + `.ai/references/task-router.md`）：第 0A 步从"只读 `stacks`"扩展为"读 `stacks` + `tools`"，`task_router` YAML 增加 `tools` 字段。
- `AGENTS.md`：加载范围章补"`.ai/` 是唯一复制单元"与工具范围；硬约束补"改画像后必须重跑 `gen_bridges.py`"。
- `packs.md`：目录约定、画像字段、加载机制、新增 pack 步骤（八步 → 九步，新增"加触发域"）、坑从四个变五个（新增"直接编辑根目录桥接产物"）。
- `tool-compatibility.md`：整篇重写（原文件标题与列表项错位、层级混乱），补工具开关与"只引用不内联"的接桥设计。
- `README.md` / `.ai/README.md`（新增）/ 使用教程 §2、§16、§17、附录 A。

## 3. 为什么不选其他方案

| 方案 | 否决理由 |
| --- | --- |
| 把工具配置也塞进 `.ai/`，用软链接指回根 | 软链接在 Windows / Git / 压缩包 / 网盘同步下不可靠；且多数工具不做链接解析。 |
| 保留 `.agent/`，只在 `.ai/` 放"其余" | 仍然要复制两个目录 + 仍有两个真相层的困惑；`.agent` 这个名字也不含任何语义。 |
| 改名为 `.agent/skills-android/` 而保留 `.agent/` 前缀 | 只解决了命名一致性，没解决"复制单元不是一个"的核心问题。 |
| 干脆不管工具产物，靠文档提醒删 | 靠人记的事一定会漏（这正是原布局的痛点）。 |

## 4. 验证

```bash
# 幂等：连跑两次，第二次应无 Pruned / Removed
python .ai/scripts/gen_bridges.py
python .ai/scripts/gen_bridges.py

# 工具开关端到端（实测数据见下表）
#   改 .ai/project/project-profile.yml 的 tools → 重跑 → 看根目录

# 技术栈探测（模板仓库自身应输出 detected:unknown —— .ai/ 已被排除）
python .ai/scripts/detect_stack.py .

# 榜单先验（3 个源应全 ok；--offline 应触发防护不覆盖 catalog）
python .ai/scripts/model_sync.py
python .ai/scripts/model_sync.py --check
python .ai/scripts/model_sync.py --offline

# 语法
python -m py_compile .ai/scripts/detect_stack.py .ai/scripts/gen_bridges.py .ai/scripts/model_sync.py
```

实测结果（`stacks: [android]`，2026-09-28）：

| 画像 `tools` | 生成桥接数 | 剪除 | 根目录条目 |
| --- | --- | --- | --- |
| 全 8 个工具 | 77 | — | 12 |
| `[workbuddy]` | 23 | 54 个文件 + 5 个空目录 | 4 |
| `[cursor, claude]` | 49 | 23 个文件 + 25 个空目录 | 5 |

- 幂等：连续两次运行，第二次无 `Pruned` / `Removed`。
- 未知工具 id：只 warn 并忽略，不影响其它工具生成。
- 回退：`tools` 改回全量后桥接完整恢复。

## 5. 代价与后续

- **`.ai/` 变重**：单一目录承载了全部资产，体量集中。可接受——它本来就是版本化的工程资产，而且"一个目录"是复制安全性的前提。
- **根目录出现"产物目录"**：`.cursor/` `.workbuddy/` 等现在是产物，**不能直接编辑**。已写入 `AGENTS.md`、`.ai/README.md`、`packs.md` 第五个坑、使用教程 17.6；这类纪律性约束需要持续靠文档和评审维持，没有机制能强制。
- **`tools` 缺省＝全开**是为了向后兼容与模板仓库演示。真实项目若忘记收窄，就退化回"项目根被塞满"的旧问题——只能靠文档引导，不在脚本层强制（强制会让模板仓库自己无法全量生成）。

## 6. 追加：规格产出目录一并收进 `.ai/`

初版收口只搬了"模板资产"，**运行时产出**仍落在项目根：内核 `openspec` 技能写 `openspec/<feature>/`、Android 能力包 `android-requirements` 写 `specs/<feature>/`。这两者与"项目根只留工具强制路径"直接冲突——接入后第一次跑需求分析，根目录就多出一个 `specs/`。

### 6.1 决策

| 旧位置（运行时产出） | 新位置 |
| --- | --- |
| `openspec/<feature>/`（内核 `openspec` 技能） | `.ai/openspec/<feature>/` |
| `specs/<feature>/`（Android `android-requirements` 技能） | `.ai/specs/<feature>/` |

两条路径**保留各自的名称**（不改名为同一个），理由：`openspec/` 与 `specs/` 的字段集不同（前者是 proposal/design/api/data-model/specs/test-plan/tasks/review，后者是 brief/requirements/design/tasks/traceability），共用目录名会掩盖这个差异。代价是"同一概念两条路径"，已在 `.ai/docs/使用教程.md` 第 10 节写明：**同一项目内保持一致**，要让两者共用规格根则统一改成 `.ai/openspec/<feature>/`（需同步改 `android-requirements` SKILL 与 `orchestration-contract.md`）。

`.ai/specs/standards/`（可选的项目级约定 constitution / steering）也随之进入 `.ai/`，项目根不再需要任何自定义目录。

### 6.2 为什么不能只改一半

只改内核路径、留着 `specs/` 在根，等于"按模板主用途（Android）接入时根目录仍被污染"——收口目标对主场景失效。反过来只改 Android 路径同样不成立，因为非 Android 项目走内核链。

### 6.3 连带影响

- 规格随 `.ai/` 一起复制：新项目从模板复制 `.ai/` 时，会带上模板仓库自己的 `.ai/specs/<feature>/`。这是**已知副作用**，与 `.ai/project/model-profile.yml`（执行者档案同样是项目级状态）一致——接入后按需清理即可，不做自动化。
- 涉及文件：技能真源 `kernel/openspec`、`kernel/learning`、`packs/android/{android-requirements,android-orchestrator,android-e2e-acceptance,android-performance}`；参考层 `task-router`、`orchestration-contract`、`role-first-example`、`handoff-template`、`prompt-templates`、`verification-standard`、`openspec/template/context`；入口 `AGENTS.md`、`README.md`、`.ai/README.md`、`.ai/docs/**`。

