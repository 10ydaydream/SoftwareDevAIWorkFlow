---
name: android-bugfix
description: Use when diagnosing and fixing Android crashes, build failures, UI bugs, state bugs, flaky tests, or network/data issues.
role: dev
---

# Android Bug Fix / Android 缺陷修复

Use this skill for Android crashes, build failures, UI bugs, state bugs, flaky tests, regressions, and network/data issues.
当任务涉及 Android 崩溃、构建失败、UI 问题、状态问题、 flaky tests、回归缺陷、网络或数据问题时使用本 skill。

Always follow `AGENTS.md` first.
始终优先遵循 `AGENTS.md`。

## Inputs to Collect / 需要收集的信息

- Symptom and expected behavior / 现象与预期行为
- Reproduction steps / 复现步骤
- Logs, stack trace, or failing test output / 日志、堆栈或失败测试输出
- Device, API level, flavor, build type, and affected version when relevant / 相关时记录设备、API level、flavor、build type 和影响版本
- Recent related changes when available / 可用时查看近期相关改动

## Workflow / 工作流

1. Read `AGENTS.md`, `.ai/rules/`, relevant `.ai/references/`, suspected source files, and nearby tests. / 阅读 `AGENTS.md`、`.ai/rules/`、相关 `.ai/references/`、可疑源码和附近测试。
2. Reproduce or inspect the failure before editing when practical. / 可行时先复现或检查失败，再编辑代码。
3. Identify root cause before choosing the fix. / 先定位 root cause，再选择修复方案。
4. Apply the smallest fix that preserves existing architecture. / 使用保持现有架构的最小修复。
5. Add or update regression coverage when practical. / 可行时新增或更新回归测试。
6. Run focused verification first; run broader verification when risk is higher. / 先运行聚焦验证，高风险时再运行更广泛验证。

## Root Cause Report Template / 根因报告模板

```md
Symptom / 现象:
Root cause / 根因:
Fix / 修复:
Regression coverage / 回归覆盖:
Verification / 验证:
Risk / 风险:
```

## Checks / 检查项

- No unrelated refactor or formatting churn. / 没有无关重构或格式化噪音。
- Lifecycle, coroutine, and threading behavior remain safe. / 生命周期、协程和线程行为保持安全。
- Error handling follows project conventions. / 错误处理遵循项目约定。
- Logs do not contain private data. / 日志不包含隐私数据。
- The fix is covered by tests or has a clear manual verification note. / 修复有测试覆盖，或说明明确的手动验证。
