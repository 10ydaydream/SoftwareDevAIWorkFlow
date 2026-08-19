---
name: review
description: Perform engineering review (architecture, quality, security, performance, maintainability, coding standards) against the spec and project conventions.
role: test
---

# 工程评审（通用）

对改动做多维评审，独立于开发自验。

## 何时使用

- 实现 + 测试完成后，PR 提交前。
- 作为质量门禁（质量否决权）的一环。

## 工作流

按以下维度逐项核对（可参考 `.ai/checklists/self-review.md` / `pr-review.md`）：

1. **架构**：模块 / 服务边界、依赖方向、是否引入不当耦合。
2. **安全**：密钥 / 权限 / 数据 / 注入 / 认证授权；高危项一票否决。
3. **性能**：资源占用、耗时、是否引入 N+1 / 阻塞 / 泄漏。
4. **可维护性**：命名、重复、可读性、与现有风格一致。
5. **编码规范**：是否遵循 `AGENTS.md` + `rules` + `conventions`。
6. **验收对齐**：是否逐条满足 `specs.md` 验收标准。

产出评审结论：通过 / 需修改项（带原因与建议）。

## 输入

- 代码改动 + 规格 + 项目约定。

## 输出

- 评审结论 + 问题清单（严重级别）+ 是否签收。

## 硬约束

- 测试签收（quality sign-off）独立于开发，不被开发自验替代。
- 安全高危、性能超预算为门禁一票否决。
- 不自行批准架构级变更；命中 stop condition 上报人类。

## 相关技能

- `testing`：提供验证证据。
- `release`：评审通过后进入交付。
