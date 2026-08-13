---
name: android-requirements
description: Use at the start of any non-trivial Android task to turn messy inputs (PRD, screenshots, Figma, user stories, Slack threads) into a structured, testable spec using 2026 spec-driven development: brief → requirements (EARS) → design → tasks, with a requirement→module→test traceability matrix.
role: product
---

# Android Requirements / 需求分析（规格驱动，2026 主流）

Use this skill before implementation of any non-trivial feature, epic, or cross-module change. It converts ambiguous inputs into a version-controlled spec that both humans and AI agents can read, and that becomes the contract for everything downstream (design, tasks, code, tests).

Always follow `AGENTS.md` first.
始终优先遵循 `AGENTS.md`。

## Why spec-driven / 为什么用规格驱动

2026 年 AI 辅助开发的主流范式已从 "vibe coding" 转向 **Spec-Driven Development (SDD)**：在意图与实现之间插入一份显式规格（spec）。同一份 spec 既是设计文档，也是"完成"的定义，还是回归测试的源头。主流实现包括 GitHub Spec Kit、AWS Kiro、BMAD-METHOD —— 它们都遵循四阶段：Specify → Plan/Design → Tasks → Implement，每阶段后设人工复核门禁。

本技能把这套范式落到 Android 工作流：产出 `specs/<feature>/` 下的结构化 Markdown 工件，工具无关，可被任意 AI 编码工具（Claude Code / Cursor / Copilot / Codex / Gemini / WorkBuddy）复用。

## Inputs（多模态，2026 主流）

- 产品文档 / PRD、用户故事、Slack/会议记录、Issue。
- 截图、设计稿（Figma 链接）、交互原型、竞品参考。
- 现有仓库事实（用 `AGENTS.md` + `.ai/references/*` 核对，不凭空补全）。
- 项目既有硬约束（从 `project-rules.md`、`.ai/references/obfuscation.md` 抽取）。

## Workflow / 工作流

1. **Brief（产品意图）**：用 1 段话写清问题、成功指标、范围（in/out of scope）。技术细节留到 design。
2. **Specify → requirements.md**：把 brief 展开为结构化需求。每条需求配 **EARS** 验收标准（见下）。显式列出约束（"必须/禁止/不能"）与待确认问题（TBD → 交给人类决策，AI 不臆测）。
3. **Design → design.md**：把需求翻译为技术设计——数据模型、API 形状、模块归属（对照 `module-map.md`）、分层、导航/Deep Link、安全约束、性能目标。与需求分离，便于只改"怎么做"而不改"做什么"。
4. **Tasks → tasks.md**：把 design 拆成原子、可独立验证的任务，每条关联需求章节与验收标准。对应到合适的 specialist skill（feature-dev / ui-platform / data-network / architecture / refactor）。
5. **Traceability（追溯矩阵）**：生成 需求 → 模块/文件 → 测试 的映射表，确保每个验收标准都有落点。
6. **Hand off**：把 `specs/<feature>/` 交给 `android-orchestrator`（或直接进入实现）。任何 ambiguous 项先标红，不猜。

## EARS 验收标准 / 推荐语法

EARS（Easy Approach to Requirements Syntax）让标准对人和模型都无歧义，且能近乎一一映射到测试用例：

- **Ubiquitous**: "THE SYSTEM SHALL <需求>"
- **Event-driven**: "WHEN <触发>, THE SYSTEM SHALL <响应>"
- **State-driven**: "WHILE <状态>, THE SYSTEM SHALL <响应>"
- **Optional**: "IF <条件>, THEN THE SYSTEM SHALL <响应>"
- **Unwanted**: "IF <不期望事件>, THE SYSTEM SHALL <处理>"
- 也可用 Given/When/Then 表达用户旅程。

## Spec folder layout / 工件结构

```text
specs/
  <feature>/
    brief.md          # 产品意图 + 范围
    requirements.md   # 结构化需求 + EARS 验收标准
    design.md         # 架构/数据/API/模块归属
    tasks.md          # 原子任务 + 状态 + 关联需求
    traceability.md   # 需求→模块→测试 矩阵
  standards/          # 可选：项目级约定（constitution / steering）
```

> 与仓库既有约定兼容：`AGENTS.md` / `CLAUDE.md` / `GEMINI.md` 是 steering 文档（项目不变式）；`specs/` 是任务级上下文。工具换了，specs 依然有效。

## Constraints / 硬约束

- 不编造 API、字段、路由、资源名、模块归属（同 `AGENTS.md`）。
- 待确认项写 TBD 并交给人类；AI 不得替人类做产品/架构权衡决策。
- 安全敏感（认证、支付、加密、token 存储、架构决策）只出草稿，必须由资深工程复核。
- spec 先提交（commit），代码后动；spec 是真相来源。

## Related skills / 相关技能

- `android-orchestrator` — 接收本技能产物做拆分与派发。
- `android-architecture` / `android-feature-dev` / `android-ui-platform` / `android-data-network` — 消费 design/tasks 做实现。
- `android-e2e-acceptance` — 把 acceptance criteria 转成 E2E/验收测试。

## Output / 输出

返回 `specs/<feature>/` 路径与摘要：brief / requirements（含 EARS）/ design / tasks / traceability，并标注哪些项需人类决策。
