---
name: android-refactor
description: Use when restructuring Android code without intended behavior changes, especially module cleanup, state simplification, mapper extraction, or dependency boundary repair.
role: dev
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
- Tighten visibility from `public` to `internal` or `private` when no external caller exists. / 无外部调用方时将 `public` 收紧为 `internal` 或 `private`。
- Move a file into the correct feature root or layer according to `.ai/references/package-structure.md`. / 按 `.ai/references/package-structure.md` 把文件移动到正确的 feature root 或层。

## Packaging Refactor / 分包重构

When the task is migrating legacy layer-first code to Package By Feature, follow this order.
当任务是把 layer-first 遗留代码迁移到 Package By Feature 时，按以下顺序执行。

1. Keep packaging migration in a separate change from behavior changes. / 分包迁移与行为改动分开提交。
2. Migrate one feature at a time, never the whole project at once. / 一次只迁移一个 feature，不要整仓一次性迁移。
3. Move files first, keep names unchanged, then fix imports. / 先移动文件并保持类名不变，再修复 import。
4. Collapse the feature's public surface into its `api` layer, then mark the rest `internal`. / 把对外符号收敛到 `api` 层，其余标记 `internal`。
5. Remove cross-feature implementation imports before splitting modules. / 拆模块前先清除跨 feature 的实现 import。
6. Update `module-map.md` and run full verification after each feature migration. / 每迁移完一个 feature 就更新 `module-map.md` 并跑完整验证。

Do not mix package migration with behavior change, dependency upgrade, or API redesign.
不要把分包迁移与行为改动、依赖升级或 API 重设计混在一起。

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
