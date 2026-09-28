---
name: learning
description: Store reusable knowledge (decisions, solutions, lessons learned) back into project docs so the next task starts from a richer context.
role: knowledge
---

# 知识沉淀（通用）

把决策、方案、经验沉淀回项目文档，形成可复用资产。

## 何时使用

- 完成一个 feature / 修复 / 架构决策后。
- 发现值得记录的项目事实、反模式、踩坑、最佳实践。

## 工作流

1. **识别可沉淀内容**：关键决策与理由（ADR）、解决方案、踩坑、约定补充。
2. **更新事实层**：项目地图、API 契约、约定、模块边界（如 `.ai/references/` 体系）。
3. **存档规格**：把本次 `.ai/openspec/<feature>/` 或 `.ai/specs/<feature>/` 作为可检索事实留存。
4. **记录经验教训**：什么有效、什么无效、下次如何更快。

## 输入

- 本次任务的过程与结论。

## 输出

- 更新的项目文档 / 决策记录 / 经验条目。

## 硬约束

- 只记录经核实的项目事实，不臆测未验证信息。
- 知识更新不得引入敏感数据（密钥 / 隐私）。
- 与现有文档结构对齐，避免重复 / 冲突。

## 相关技能

- `requirement-analysis` / `openspec`：下一轮任务从更丰富的上下文起步。
