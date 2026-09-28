---
name: testing
description: Create and execute validation (unit, integration, regression) for any project, mapping each acceptance criterion to a test.
role: test
---

# 测试与验证（通用）

设计与执行验证，确保每条验收标准都有测试落点。

## 何时使用

- 实现完成后，或 `test-plan.md` 要求补齐测试。
- 回归、集成、端到端验证。

## 工作流

1. 对照 `specs.md` / 验收标准，逐条确认测试覆盖。
2. 分层测试：
   - **单元测试**：纯逻辑、领域规则、工具函数。
   - **集成测试**：跨模块 / 服务 / 外部依赖的交互。
   - **回归测试**：修复缺陷后补回归用例，防止复发。
3. 执行测试，记录通过 / 失败与证据（命令、报告、截图）。
4. 无法运行的环境（缺设备 / 服务 / 权限）说明原因与剩余风险。

## 输入

- 实现代码 + 规格 / 验收标准 + `test-plan.md`。

## 输出

- 测试套件 + 执行证据（通过率、覆盖率、失败原因）。

## 硬约束

- 每条验收标准必须映射到至少一条测试。
- 不跳过测试直接声明完成；AI 生成代码不能绕过测试 / lint / 架构审查。
- 隐私 / 密钥相关测试使用 Fake / Mock，不落真实凭证。

## 相关技能

- `implementation`：上游实现。
- `review`：独立质量签收。
- `debug`：失败用例定位。
