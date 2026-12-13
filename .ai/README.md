# `.ai/` —— AIWorkflow 工作流包

**这个目录就是整套 AI 工作流。** 把它整个复制到任意项目仓库根，再补一个根级 `AGENTS.md`，即完成接入。项目根不会被塞进一堆工作流文件。

> 详细实操见 [`.ai/docs/使用教程.md`](docs/使用教程.md)；理念与总纲见 [`.ai/docs/AI-Native-Engineering-Workflow.md`](docs/AI-Native-Engineering-Workflow.md)；给模板仓库本身看的门面是仓库根的 `README.md`。

## 1. 30 秒接入

```bash
# 1) 复制工作流包（注意带 -a 保留隐藏目录）
cp -a AIWorkflow/.ai /path/to/your-project/.ai

# 2) 建规则入口
cp /path/to/your-project/.ai/AGENTS.generic-template.md /path/to/your-project/AGENTS.md
#    （Android 项目可直接复用本模板仓库的 AGENTS.md 作为起点）

# 3) 探测技术栈，人工确认后写入画像
python .ai/scripts/detect_stack.py .        # 输出 detected:... + 证据
#    编辑 .ai/project/project-profile.yml 的 stacks 与 tools，并更新 last_verified

# 4) 生成桥接（只生成 tools 里声明的工具；自动剪除出范围的残留）
python .ai/scripts/gen_bridges.py
```

到此为止项目根新增的条目数：

| 画像 | 根目录新增 | 根目录条目（不含 `.gitignore`） |
| --- | --- | --- |
| `tools: [workbuddy]` | `.workbuddy/` | 4：`.ai/`、`.workbuddy/`、`AGENTS.md`、`README.md` |
| `tools: [cursor, claude]` | `.cursor/`、`.claude/`、`CLAUDE.md` | 5 |
| 全部 8 个工具 | 8 项工具产物 | 12 |

## 2. 目录导览

```text
.ai/
├── project/                # ★★ 硬隔离区：升级永不触碰（新增项目内容一律写这里）
│   ├── project-profile.yml # 项目画像：stacks（加载哪些能力包）+ tools（生成哪些桥接）
│   ├── model-profile.yml   # 执行者能力档案：六轴评级 / 探测证据 / incidents
│   ├── model-benchmarks.local.yml  # 离线 / 内网手工基准覆盖
│   ├── rules/project-rules.md      # 项目规则与事实
│   ├── prompts/project.prompt.md   # 项目 Overlay
│   ├── references/         # 事实层：architecture.md package-structure.md module-map.md
│   │                       #   key-classes.md api-contracts.md conventions.md
│   │                       #   obfuscation.md android-kotlin-defaults.md role-first-example.md
│   └── specs/<feature>/    # 运行时生成的规格（android-requirements）
├── AGENTS.generic-template.md  # 非 Android 项目的 AGENTS.md 填空模板（改名即用）
├── rules/                  # common-rules.md（内核，升级可覆盖）
├── references/             # 内核规范（12 个，跨项目稳定，升级可覆盖）
│   ├── goal-brief.md spec-inputs.md task-router.md verification-standard.md anti-patterns.md
│   ├── handoff-template.md prompt-templates.md orchestration-contract.md
│   └── model-capability.md packs.md tool-compatibility.md enforcement-layer.md
├── checklists/             # self-review / pr-review
├── prompts/                # common.prompt.md（project.prompt.md 已移入 project/）
├── skills/                 # ★ 技能真源（唯一）
│   ├── kernel/             # 内核技能（11 个，跨项目，始终加载）
│   └── packs/<stack>/      # 能力包技能（android 13 个；新栈按约定新增）
├── bridges/                # 手写桥接源（脚本复制到项目根）
│   ├── workbuddy/<skill>/SKILL.md   # WorkBuddy 薄壳（含人工打磨的中文触发描述）
│   └── cursor/*.mdc                 # Cursor 手写规则
├── scripts/                # detect_stack / detect_arch / gen_bridges / model_sync / zh_primary
├── openspec/template/      # 8 个规格模板（context/proposal/design/api/data-model/test-plan/tasks/review）
├── specs/<feature>/        # ★ 运行时生成（android-requirements）；内核等价路径为 openspec/<feature>/
├── model-sources.yml       # 外部榜单登记 + 榜单指标 → 能力轴折算表
├── model-benchmarks.local.yml  # 离线/内网手工基准覆盖
├── model-catalog.yml       # 自动生成的榜单先验（勿手工编辑）
└── docs/                   # 使用教程、方法论文档、proposals/（ADR）
```

## 3. 什么留在项目根，为什么

工具**强制**在固定路径查找配置，这些搬不进 `.ai/`，只能由脚本生成：

| 工具 | 根路径 |
| --- | --- |
| 所有工具 | `AGENTS.md`（通用规则入口，唯一的必需根文件） |
| WorkBuddy | `.workbuddy/skills/` |
| Cursor | `.cursor/rules/` |
| Claude Code | `.claude/commands/`、`CLAUDE.md` |
| Codex CLI | `agents.toml` |
| Windsurf | `.windsurfrules` |
| Aider | `.aider.conf.yml` |
| GitHub Copilot | `.github/copilot-instructions.md` |
| Gemini | `GEMINI.md` |

所以"让项目根干净"的正确手段**不是搬运，而是少生成**——把 `.ai/project/project-profile.yml` 的 `tools` 收窄到实际使用的工具。

## 4. 改动纪律（别踩的坑）

1. **技能只改 `.ai/skills/**`**：`.ai/bridges/workbuddy/` 是薄壳（只写"去读哪个真源"），`.workbuddy/skills/` 是脚本产物。改流程只动 `.ai/skills/**`。
2. **手写桥接只放 `.ai/bridges/`**：直接编辑根目录的 `.workbuddy/skills/*/SKILL.md` 或 `.cursor/rules/*.mdc`，下次跑脚本会被覆盖或剪掉，改动静默丢失。
3. **改完必刷桥接**：动了技能、`stacks` 或 `tools` 后重跑 `python .ai/scripts/gen_bridges.py`。首行应显示正确的 `profile: stacks = [...]` 与 `tools: [...]`。
4. **画像与事实对齐**：`stacks` 是显式声明，不靠 AI 猜。事实变化后更新 `last_verified`。
5. **新增技术栈＝加一个能力包**（`.ai/skills/packs/<stack>/`），**不是**复制第二份工作流模板。判据见 `.ai/references/packs.md`。
6. **模板内容 vs 项目内容**：`.ai/project/` 是硬隔离区，升级永不触碰；新增项目特有文件一律写入该目录。用 `python .ai/scripts/upgrade.py <模板路径>` 安全升级。判据见 `.ai/docs/proposals/template-vs-project-content.md`。
7. **换行符**：本仓库入库文本统一 **CRLF**（含脚本产出）。手写新文件后确认一次。

## 5. 与旧版布局的差异

早期版本把技能真源放在 `.agent/skills-generic/` 与 `.agent/skills*/`，画像与 ADR 放在仓库根，复制时要记得带上 `.agent/`、`docs/`、`openspec/`、5 个根级 md 等多个分散位置（隐藏目录尤其容易漏）。现已全部收进 `.ai/`，`.agent/` 不再存在。决策留档见 [`docs/proposals/consolidate-into-ai-directory.md`](docs/proposals/consolidate-into-ai-directory.md)。

## 相关文件

- [`docs/使用教程.md`](docs/使用教程.md) — 从复制到交付的完整实操（含第 1 步「复制 → 校准画像 → 生成桥接」）。
- [`references/packs.md`](references/packs.md) — 内核/能力包边界、`tools` 与根目录收敛、新增 pack 步骤。
- [`references/tool-compatibility.md`](references/tool-compatibility.md) — 各工具接入方式与触发域。
- [`references/enforcement-layer.md`](references/enforcement-layer.md) — rules 软 / hooks+CI 硬的检查点定义。
- [`scripts/upgrade.py`](scripts/upgrade.py) — 安全升级器（只更新模板区，保留 project/）。
