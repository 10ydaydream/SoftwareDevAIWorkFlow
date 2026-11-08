---
name: android-requirements
description: Use at the start of any non-trivial Android task to turn messy inputs (PRD, screenshots, Figma, user stories, Slack threads) into a structured, testable spec using 2026 spec-driven development: brief → requirements (EARS) → design → tasks, with a requirement→module→test traceability matrix.
role: product
---
# 需求分析（规格驱动，2026 主流）

Use this skill before implementation of any non-trivial feature, epic, or cross-module change. It converts ambiguous inputs into a version-controlled spec that both humans and AI agents can read, and that becomes the contract for everything downstream (design, tasks, code, tests).

## 为什么用规格驱动
- 产品文档 / PRD、用户故事、Slack/会议记录、Issue。
- 截图、设计稿（Figma 链接）、交互原型、竞品参考。
- 现有仓库事实（用 `AGENTS.md` + `.ai/references/*` 核对，不凭空补全）。

> **同时有 PRD + 交互图 + UI 稿时，先按 `.ai/references/spec-inputs.md` 走一遍**（材料切片 → 权威顺序 → 三张抽取表 → 缺口清单 → 带来源标注的产出物）。那份文件解决"材料之间冲突、材料有缺口"的问题；本技能解决"怎么组织成规格"。跳过前者直接写 requirements.md，冲突与缺口会被静默推断掉。

## 工作流
1. **Brief（产品意图）**：用 1 段话写清问题、成功指标、范围（in/out of scope）。技术细节留到 design。
2. **Specify → requirements.md**：把 brief 展开为结构化需求。每条需求配 **EARS** 验收标准（见下）。显式列出约束（"必须/禁止/不能"）与待确认问题（TBD → 交给人类决策，AI 不臆测）。
3. **Design → design.md**：把需求翻译为技术设计——数据模型、API 形状、模块归属（对照 `module-map.md`）、分层、导航/Deep Link、安全约束、性能目标。与需求分离，便于只改"怎么做"而不改"做什么"。
4. **Tasks → tasks.md**：把 design 拆成原子、可独立验证的任务，每条关联需求章节与验收标准。对应到合适的 specialist skill（feature-dev / ui-platform / data-network / architecture / refactor）。
5. **Traceability（追溯矩阵）**：生成 需求 → 模块/文件 → 测试 的映射表，确保每个验收标准都有落点。
## EARS 验收标准 / 推荐语法

- **Ubiquitous**: "THE SYSTEM SHALL <需求>"
- **Event-driven**: "WHEN <触发>, THE SYSTEM SHALL <响应>"
- **State-driven**: "WHILE <状态>, THE SYSTEM SHALL <响应>"
- **Optional**: "IF <条件>, THEN THE SYSTEM SHALL <响应>"
- **Unwanted**: "IF <不期望事件>, THE SYSTEM SHALL <处理>"
## 工件结构

```text
.ai/specs/
  <feature>/
    brief.md          # 产品意图 + 范围
    requirements.md   # 结构化需求 + EARS 验收标准
    design.md         # 架构/数据/API/模块归属
    tasks.md          # 原子任务 + 状态 + 关联需求
    traceability.md   # 需求→模块→测试 矩阵
  standards/          # 可选：项目级约定（constitution / steering）
```

## 硬约束
- 不编造 API、字段、路由、资源名、模块归属（同 `AGENTS.md`）。
- 待确认项写 TBD 并交给人类；AI 不得替人类做产品/架构权衡决策。
- 安全敏感（认证、支付、加密、token 存储、架构决策）只出草稿，必须由资深工程复核。
## 相关技能
- `android-orchestrator` — 接收本技能产物做拆分与派发。
- `android-architecture` / `android-feature-dev` / `android-ui-platform` / `android-data-network` — 消费 design/tasks 做实现。

## 输出
