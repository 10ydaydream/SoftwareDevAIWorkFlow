# 跨工具兼容性矩阵 / Cross-Tool Compatibility Matrix

本文件说明 AIWorkflow 的七类资深角色模型（及配套 skills、编排契约）在各主流 AI 编码工具下的**自动生效范围**与**接入方式**。配套规则见 `AGENTS.md`（角色与职责、编排模式、跨工具角色约束）与 `.agent/skills/android-orchestrator`（role-first 路由）。

## 一句话结论

- **角色模型（7 角色 / 权威 / 门禁）写在 `AGENTS.md`**：只要工具加载 AGENTS.md，就会被理解并应遵循。这是真正跨工具的一层。
- **技能（`.agent/skills/*`）是 Markdown 指令**：任何工具都能读懂照做；但"按角色自动触发技能"只有 WorkBuddy 原生支持，其余需接桥。
- **子 agent 编排（role-first 拆分+派发+汇总）**：仅在具备 sub-agent 能力的工具中可自动化；契约 schema 是通用文本，任何工具可遵循，但"真去 spawn 角色子 agent"取决于工具。

## 兼容性矩阵

| 工具 Tool | 自动加载 AGENTS.md | 把 `.agent/skills` 当技能识别 | 子 agent 编排能力 | 自动生效 | 需要接桥 |
|---|---|---|---|---|---|
| WorkBuddy | ✅ 仓库根直接读 | ✅（`.workbuddy` 薄壳 → `.agent` 真源） | ✅ Agent / sub-agent | 角色模型 + 技能触发 + 编排 全链路 | 无 |
| Codex CLI | ✅ 原生 | ⚠️ 需折入 / 引用 AGENTS.md | ✅ Multi-Agent v2（TOML 角色，常 8 并发） | 角色模型 + 编排 | 技能 → 写入/引用 AGENTS.md 或命令 |
| Claude Code | ⚠️ 需 `CLAUDE.md` 一行 `@AGENTS.md` | ⚠️ 用自有 commands / skills | ✅ Dynamic Workflows（脚本扇出，16 并发 / 1000） | 角色模型（import 后）+ 编排 | 技能 → Claude commands；CLAUDE.md 导入 |
| Cursor | ✅ 与 `.cursor/rules` 并列 | ⚠️ 需转 `.cursor/rules/*.mdc` | 🔶 Background Agents（弱） | 角色模型 | 技能 → `.mdc` 规则 |
| Gemini CLI | ✅ 原生（或经 GEMINI.md） | ⚠️ 需引用 | 🔶 Agent mode（弱） | 角色模型 | 技能 → instructions 引用 |
| GitHub Copilot Agent | ✅ AGENTS.md + copilot-instructions.md | ⚠️ 需 instructions | 🔶 单 agent（弱） | 角色模型 | 技能 → instructions；编排受限 |
| Windsurf | ✅ 原生 | ⚠️ 规则 | 🔶 中 | 角色模型 | 技能 → 规则 |
| Aider | 🔶 需 `.aider.conf.yml` 指向 | ❌ | ❌ | 仅角色模型（若指向） | 桥接配置 |

图例：✅ 原生 / 🔶 部分或需配置 / ⚠️ 需接桥 / ❌ 不支持。

注："按角色触发技能"在各工具是否可行、如何落地，见下方「技能层按角色自动触发（跨工具）」一节——**这不是某个工具私有能力，而是靠 `AGENTS.md` 路由表 + 各工具原生接桥共同实现**。

## 各工具接入要点

### 已原生 / 半原生（复制仓库即生效）
- **WorkBuddy / Codex / Gemini / Cursor / Copilot / Windsurf**：确保复制时带上隐藏目录 `.ai/`、`.agent/`，角色模型随 AGENTS.md 自动加载。

### 需一行桥接
- **Claude Code**：确保仓库根 `CLAUDE.md` 含 `@AGENTS.md`（或软链 `ln -s AGENTS.md CLAUDE.md`）。本仓库已有 `CLAUDE.md` 入口，确认其 import 即可。

### 技能接桥（让"按角色触发技能"在原生外工具也生效）
- **Claude Code**：把 `.agent/skills/<name>/SKILL.md` 内容转为 `/<name>` command（或放进 `~/.claude/skills/`）。
- **Cursor**：将关键技能（orchestrator / requirements / e2e-acceptance / security / performance）转为 `.cursor/rules/*.mdc` 并 `@` 引用。
- **Copilot / Gemini**：在 `copilot-instructions.md` / `GEMINI.md` 中引用技能路径，或在对话中 `@` 对应文件。
- **Codex**：技能内容可直接并入 `AGENTS.md`，或放在 `~/.codex/AGENTS.override.md` 跨项目共享。

### 子 agent 编排降级方案（工具无强编排能力时）
即便工具不能自动 spawn 角色子 agent，也应**等效遵循角色门禁**：
1. 单 agent 仍按"产品 → 架构 → 开发 → 测试 →（发布 / 安全 / 性能）"顺序推进，不跳过 Test sign-off 与 Security / Performance 门禁。
2. 每个阶段产出仍用 `orchestration-contract.md` 的 brief / deliverable 结构，关键门禁（测试独立签收、安全高危、性能超预算）未过则回流 spec / design。
3. 命中 `AGENTS.md` stop condition 一律上报人类。

## 不能"自动识别"的情形
- 工具完全不读 AGENTS.md 且无入口文件（极少见）：需为该工具建立入口（参考 `README.md`「跨工具入口」）。
- 工具无 sub-agent 能力：编排自动化退化为主 agent 串行执行 + 门禁自检，不会真的并行 spawn 子 agent。
- 角色门禁是"指令约束"而非"运行时强制"：最终靠 agent 遵守 stop condition 与签收规则，无法被工具硬拦截。

## 技能层按角色自动触发（跨工具）

**直接回答用户问题**：是否存在"让各 AI 工具也能按角色自动触发技能"的方式？——**有，但不是一个统一的运行时开关，而是"通用指令路由 + 各工具原生接桥"两层组合**。角色→技能的映射写在 `AGENTS.md` → `android-orchestrator` 路由表，这是跨工具通用的一层；各工具再用自己的原生格式把技能内容"常驻"进上下文，编排 agent 按角色路由时即可调用。**唯一不能跨工具的是"运行时自动 spawn 角色子 agent 并行执行"**（仅 WorkBuddy / Claude Code / Codex 支持），其余工具由单 agent 按角色链顺序扮演、等效触发。

### 通用机制（真正跨工具的那层）

1. **指令级路由（已在仓库就位）**：`android-orchestrator` 的 Role→Skill 路由表规定"先定 `role`，再读 `.agent/skills/<对应技能>/SKILL.md` 照做"。任何加载 `AGENTS.md` 的 agent 都会如此执行——无论它运行在哪个工具里。
2. **单 agent 顺序扮演（无 sub-agent 时的等效触发）**：当工具有 sub-agent 能力时，主 agent 把 T-001~T-005 真并行 spawn；没有时，同一 agent 按"产品→架构→开发→测试→（安全/性能）"依次扮演每个角色、每段都去读对应技能 SKILL.md。**门禁结论同样写进 `role_signoff`**，产物结构不变。

### 各工具接桥配方

| 工具 | 让"按角色触发技能"生效的做法 |
|---|---|
| WorkBuddy | 原生 `.workbuddy/skills/*` 薄壳 → `.agent/skills/*`，路由表驱动自动触发（已完成）。 |
| Claude Code | 每个技能做成 `/command`（`~/.claude/commands/<name>.md` 或项目 `.claude/commands/`）或用 Skills 机制；Dynamic Workflows 里 manager 直接调 `/android-security` 等。CLAUDE.md 已 `@AGENTS.md`。 |
| Codex CLI | `agents.toml` 定义 role agent 并内嵌对应技能指令；Multi-Agent v2 spawn；或把技能内容并入 `AGENTS.md` / `~/.codex/AGENTS.override.md` 跨项目共享。 |
| Cursor | 技能转 `.cursor/rules/<name>.mdc`（`globs` 自动挂载 + **只引用、不内联**技能文件，agent 路由到该角色时按需 `read` 对应 SKILL.md，避免每次编辑灌入全部技能）；另设 `android-role-routing.mdc`（`alwaysApply: true`）常驻角色模型与路由表。注：Cursor 不会真正"按角色自动触发"，靠规则挂载 + 按需读取实现等效触发。 |
| Gemini CLI | 在 `GEMINI.md` / settings 中引用技能路径，或对话里 `@` 拉取；Agent mode 下先读引用文件。 |
| GitHub Copilot Agent | `copilot-instructions.md` 固定引用技能路径（或放入 Workspace Instructions）；对话中 `@`。编排能力弱，多为单 agent 顺序扮演。 |
| Windsurf | 规则内嵌技能内容，自动加载；同 Cursor 思路，靠单 agent 路由触发。 |
| Aider | `.aider.conf.yml` 指向 + 命令读技能文件；以引用方式让 agent 在对应阶段遵循。 |

### "自动"的边界（避免误解）

- **运行时自动 spawn 角色子 agent 并行执行**：仅 WorkBuddy / Claude Code / Codex。
- **按角色路由并让对应技能内容生效**：所有读 `AGENTS.md` 的工具都能做到（指令级路由 + 接桥）。
- **门禁（Test / Security / Performance 一票否决）**：是契约约束，靠 `role_signoff.gate + passed` 表达，不依赖工具强制——见 [role-first-example.md](role-first-example.md)。

> 一句话：**"按角色自动触发技能"在各工具都可行，只是"自动"的程度不同——强编排工具真并行 spawn，弱编排工具由单 agent 按路由表顺序等效触发；技能内容本身通过原生接桥常驻上下文。**

## 相关文件
- `AGENTS.md` — 角色与职责、编排模式、跨工具角色约束（强制）。
- `.agent/skills/android-orchestrator/SKILL.md` — role-first 路由表。
- `.ai/references/orchestration-contract.md` — brief / deliverable / `role_signoff` 契约。
- `README.md` — 目录结构、AI 提供商适配表、复制清单。
