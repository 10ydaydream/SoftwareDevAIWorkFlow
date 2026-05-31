---
name: android-refactor
description: Use when restructuring Android code without intended behavior changes, especially module cleanup, state simplification, mapper extraction, or dependency boundary repair.
---

# Android Refactor / Android 重构

Use this skill when restructuring Android code without intended behavior changes, especially module cleanup, state simplification, mapper extraction, dependency boundary repair, or readability cleanup.
当任务是在不改变行为的前提下重组 Android 代码时使用本 skill，例如模块清理、状态简化、mapper 抽取、依赖边界修复或可读性清理。

Always follow `AGENTS.md` first.
始终优先遵循 `AGENTS.md`。

## Workflow / 工作流

1. State the behavior-preservation goal explicitly. / 明确说明保持行为不变的目标。
2. Read module boundaries, architecture docs, target source files, and relevant tests. / 阅读模块边界、架构文档、目标源码和相关测试。
3. Define the minimal refactor scope. / 确定最小重构范围。
4. Separate mechanical changes from semantic changes. / 将机械性改动和语义性改动分开处理。
5. Preserve public APIs unless the user explicitly requested API changes. / 除非用户明确要求，否则保持 public APIs 不变。
6. Run tests before and after when practical, or at least after the refactor. / 可行时在重构前后都运行测试，至少在重构后运行。

## Allowed Refactor Examples / 允许的重构示例

- Extract repeated mapper logic. / 抽取重复 mapper 逻辑。
- Rename private symbols for clarity. / 为清晰性重命名 private 符号。
- Move code into an existing shared module only when ownership is documented. / 仅在归属已记录时，将代码移动到既有 shared module。
- Simplify UI State without changing rendering behavior. / 在不改变渲染行为的前提下简化 UI State。
- Replace duplicated local helpers with existing project helpers. / 用项目已有 helper 替代重复的本地 helper。

## Stop Conditions / 停止条件

Stop and ask for confirmation when the refactor requires any of the following.
当重构需要以下内容时，先停止并请求确认。

- New public API / 新 public API
- New module dependency / 新模块依赖
- Dependency upgrade / 依赖升级
- Database or network contract change / 数据库或网络契约变化
- Large file movement across ownership boundaries / 跨 ownership boundary 的大规模文件移动
- Behavior change that was not requested / 未被要求的行为变化

## Checks / 检查项

- Behavior remains unchanged or every behavior change is explicitly requested. / 行为保持不变，或每个行为变化都被明确要求。
- Public contracts remain compatible. / public contract 保持兼容。
- Tests, snapshots, or manual verification cover the touched behavior. / 测试、快照或手动验证覆盖受影响行为。
- No unrelated formatting churn. / 没有无关格式化噪音。
