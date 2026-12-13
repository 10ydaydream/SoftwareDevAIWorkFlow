# 跨工具兼容性矩阵 / Tool Compatibility

## 0. 三层分离

| 层 | 载体 | 跨工具程度 |
| --- | --- | --- |
| **角色模型**（7 角色 / 权威 / 门禁 / 协作链） | `AGENTS.md` | 最高 —— 只要工具读 `AGENTS.md` 就应遵循，无需任何桥接 |
| **技能流程**（Markdown 指令） | `.ai/skills/kernel/*`（内核）+ `.ai/skills/packs/<stack>/*`（能力包） | 高 —— 任何能读文件的 agent 都能照做，但**按角色自动触发**需要接桥 |
| **事实参考**（架构 / 分包 / 模块地图 / 契约） | `.ai/rules/`、`.ai/references/`、`.ai/checklists/` | 高 —— 同样只是 Markdown，靠 `AGENTS.md` 的索引被按需读取 |

> 结论：**真正跨工具的只有 `AGENTS.md` + `.ai/` 这套 Markdown**。各工具目录（`.cursor/` `.claude/` …）只是"让某个工具能自动看到它"的接桥，是**可选产物**。

## 1. 工具开关：只生成用到的桥接

`.ai/project/project-profile.yml` 的 `tools:` 决定生成哪些桥接。缺省（不写该字段）＝全部生成，仅供模板仓库/展示用；**真实项目应只填用到的工具**，这是让项目根保持干净的唯一手段。

| 工具 id | 桥接产物 | 是否可搬进 `.ai/` |
| --- | --- | --- |
| `workbuddy` | `.workbuddy/skills/<skill>/SKILL.md`（复制自 `.ai/bridges/workbuddy/`） | ❌ 工具强制路径 |
| `cursor` | `.cursor/rules/<skill>.mdc` + `android-role-routing.mdc`（生成）、`android-ai-agent.mdc`（复制自 `.ai/bridges/cursor/`） | ❌ |
| `claude` | `.claude/commands/<skill>.md` + `CLAUDE.md` | ❌ |
| `codex` | `agents.toml` | ❌ |
| `windsurf` | `.windsurfrules` | ❌ |
| `aider` | `.aider.conf.yml` | ❌ |
| `copilot` | `.github/copilot-instructions.md` | ❌ |
| `gemini` | `GEMINI.md` | ❌ |

切换 `tools` 后重跑 `.ai/scripts/gen_bridges.py`：出范围的桥接会被剪除，空目录一并清掉（见 `packs.md` 第 7.1 节）。

## 2. 各工具接入方式

| 工具 | 读 `AGENTS.md` | 技能触发 | 子 agent 编排 | 技能接桥方式 |
| --- | --- | --- | --- | --- |
| **WorkBuddy** | ✅ 仓库根直接读 | ✅ 原生（薄壳 → `.ai/skills/**` 真源） | ✅ Agent / sub-agent | 已在仓库就位（`tools` 含 `workbuddy` 即生成） |
| **Claude Code** | ⚠️ 经 `CLAUDE.md` 指向 | ⚠️ 用自有 commands | ✅ Dynamic Workflows（扇出，16 并发 / 1000） | 技能 → `.claude/commands/<name>.md`；`CLAUDE.md` 做索引 |
| **Codex CLI** | ✅ 原生 | ⚠️ 需折入 / 引用 | ✅ Multi-Agent v2（TOML 角色，常 8 并发） | 技能 → `agents.toml` 的 `[agents.<name>]` |
| **Cursor** | ✅ 与 `.cursor/rules` 并列 | ⚠️ 需 `.mdc` 规则 | 🔶 Background Agents（弱） | 技能 → `.cursor/rules/<name>.mdc`（`globs` 自动挂载 + **只引用不内联**） |
| **Gemini CLI** | ✅ 原生（或经 `GEMINI.md`） | ⚠️ 需引用 | 🔶 Agent mode（弱） | 技能 → `GEMINI.md` 索引 + 对话中 `@` |
| **GitHub Copilot Agent** | ✅ `AGENTS.md` + `copilot-instructions.md` | ⚠️ 需 instructions | 🔶 单 agent（弱） | 技能 → `.github/copilot-instructions.md` 固定引用 |
| **Windsurf** | ✅ 原生 | ⚠️ 规则 | 🔶 中 | 技能 → `.windsurfrules` 映射表 |
| **Aider** | ⚠️ 经 `read:` 列表 | ⚠️ 对话中 `@` | ❌ 无 | 技能 → `.aider.conf.yml` 的 `read:` + `@` 引用 |

**两条能力边界**：

- **运行时自动 spawn 角色子 agent 并行执行**：仅 WorkBuddy / Claude Code / Codex。
- **按角色路由并让对应技能内容生效**：所有读 `AGENTS.md` 的工具都能做到（指令级路由 + 各工具接桥）。

## 3. 技能接桥的关键设计

- **只引用、不内联**：桥接文件只写"该角色应去读哪个 `SKILL.md`"，不复制技能正文。否则技能一改就要同步 N 份，必然漂移。例：Cursor `.mdc` 只给路径 + `globs`，agent 路由到该角色时才 `read` 对应文件。
- **触发域即条件加载**：Cursor `.mdc` 用 `globs` 把技能挂到相关文件类型上（`**/*.kt` 等）；内核技能用 `alwaysApply: false` 按需加载，只有 `android-role-routing.mdc` 常驻。这是最省力的等效条件加载。
- **手写内容放 `.ai/bridges/`**：WorkBuddy 薄壳的中文触发描述、Cursor 手写规则这类"措辞需要人工打磨"的桥接，真源在 `.ai/bridges/<tool>/`，由脚本复制出去；**不要直接改根目录的产物**。

## 4. 工具无编排能力时的降级方案

即便工具不能自动 spawn 角色子 agent，也必须**等效遵循角色门禁**：

1. 单 agent 仍按"产品 → 架构 → 开发 → 测试 →（发布 / 安全 / 性能）"顺序推进，**不跳过** Test sign-off 与 Security / Performance 门禁。
2. 每个阶段产出仍用 `.ai/references/orchestration-contract.md` 的 brief / deliverable 结构；关键门禁（测试独立签收、安全高危、性能超预算）未过则回流 spec / design。
3. 不得因为"工具弱"就降低验证级别（`verification_level` 由 Task Router 定，与工具无关）。

## 5. 不能自动识别的情形

- 工具完全不读 `AGENTS.md` 且无入口文件（极少见）：需按该工具机制手工建入口。
- 工具无 sub-agent 能力：编排退化为单 agent 串行 + 门禁自检，不会真的并行 spawn。
- 技能真源里的**语义判断**（该不该进内核、该不该分叉）：不能自动识别，按 `.ai/references/packs.md` 的判据人工定。

## 相关文件

- `AGENTS.md` — 角色与职责、编排模式、跨工具角色约束（强制）。
- `.ai/skills/packs/android/android-orchestrator/SKILL.md` — role-first 路由表。
- `.ai/references/orchestration-contract.md` — brief / deliverable / `role_signoff` 契约。
- `.ai/references/packs.md` — 内核/能力包边界、目录约定、`tools` 与根目录收敛。
- `.ai/scripts/gen_bridges.py` — 桥接生成与剪枝的实现。
