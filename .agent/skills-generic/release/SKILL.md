---
name: release
description: Prepare release artifacts (changelog, release notes, version summary, migration notes) and verify build/CI before shipping.
role: release
---

# 发布交付（通用）

准备发布产物与交付说明，确保可发布、可回滚。

## 何时使用

- 评审通过、测试通过后，准备发布 / 合入主干 / 打标签。
- 需要 changelog / release notes / 迁移说明。

## 工作流

1. **汇总变更**：从本次改动生成变更摘要（按 Conventional Commits 聚合）。
2. **生成 Changelog**：用户可见的变更、破坏性行为、升级步骤。
3. **生成 Release Notes**：亮点、已知问题、回滚预案。
4. **迁移说明（如适用）**：schema / 配置 / API 破坏性变更与迁移步骤。
5. **验证**：构建通过、CI 绿、关键路径自测或说明未运行原因。

## 输入

- 已评审通过的改动 + 规格 / 任务。

## 输出

- Changelog + Release Notes + 版本摘要（+ Migration Notes）+ 可发布产物。

## 硬约束

- 构建 / 测试 / 评审未过不发布。
- 破坏性变更必须有迁移说明与回滚预案。
- 不暴露密钥 / 令牌；发布产物不含敏感信息。

## 相关技能

- `review`：发布前门禁。
- `learning`：沉淀本次发布的经验。
