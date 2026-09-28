---
name: android-bugfix
description: Use when diagnosing and fixing Android crashes, build failures, UI bugs, state bugs, flaky tests, or network/data issues.
role: dev
---
# Android 缺陷修复


## 需要收集的信息
- 现象与预期行为
- 复现步骤
- 日志、堆栈或失败测试输出
- 相关时记录设备、API level、flavor、build type 和影响版本
- 可用时查看近期相关改动

## 工作流
1. 阅读 `AGENTS.md`、`.ai/rules/`、相关 `.ai/references/`、可疑源码和附近测试。
2. 可行时先复现或检查失败，再编辑代码。
3. 先定位 root cause，再选择修复方案。
4. 使用保持现有架构的最小修复。
5. 可行时新增或更新回归测试。
6. 先运行聚焦验证，高风险时再运行更广泛验证。
## 根因报告模板

```md
Symptom / 现象:
Root cause / 根因:
Fix / 修复:
Regression coverage / 回归覆盖:
Verification / 验证:
Risk / 风险:
```

## 检查项
- 没有无关重构或格式化噪音。
- 生命周期、协程和线程行为保持安全。
- 错误处理遵循项目约定。
- 日志不包含隐私数据。
- 修复有测试覆盖，或说明明确的手动验证。
