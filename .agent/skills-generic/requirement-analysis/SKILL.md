---
name: requirement-analysis
description: Use at the start of any non-trivial task in ANY project to turn messy inputs (PRD, issue, user feedback, screenshot, meeting notes) into a structured, testable requirement document before any code is written.
role: product
---

# 需求分析（通用 / 跨项目）

把模糊输入转化为可测工程需求。与具体语言 / 框架无关，适用于后端、前端、移动端、数据、基础设施等任何项目。

## 何时使用

- 新功能、epic、跨模块改动、重构前的范围澄清。
- 输入是 PRD / Issue / 用户反馈 / 截图 / 会议记录 / 口头描述等任何非结构化来源。

## 工作流

1. **阅读上下文**：先读 `AGENTS.md`、相关 `rules/references`、目标仓库现有代码与约定，不凭空补全。
2. **明确目标**：用 1 段话写清业务目标、成功指标、范围（in / out of scope）。
3. **识别风险**：受影响模块 / 服务 / 契约、兼容性、性能、安全、数据迁移风险。
4. **提出待确认问题**：把歧义点列为 TBD，交给人类决策；AI 不臆测产品 / 架构权衡。
5. **产出需求文档**：结构化的 Requirement 文档（含验收标准，推荐 EARS 句式）。

## 输入

- 用户需求 / 原始输入。

## 输出

- 需求文档：目标、范围、非目标、验收标准、风险、待确认项。

## 硬约束

- 不编造 API、字段、路由、资源名、模块归属。
- 待确认项写 TBD 并交给人类；AI 不得替人类做产品 / 架构权衡。
- 安全敏感（认证、支付、加密、token 存储、重大架构决策）只出草稿，须资深工程复核。

## 相关技能

- `openspec`：把需求文档进一步展开为 proposal / design / specs / tasks。
- `task-breakdown`：把设计拆为原子任务。
