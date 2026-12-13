---
name: android-refactor
description: Use when restructuring Android code without intended behavior changes, especially module cleanup, state simplification, mapper extraction, or dependency boundary repair.
role: dev
---

# Android 重构



## 工作流
1. 明确说明保持行为不变的目标。
2. 阅读模块边界、架构文档、目标源码和相关测试。
3. 确定最小重构范围。
4. 将机械性改动和语义性改动分开处理。
5. 除非用户明确要求，否则保持 public APIs 不变。
6. 可行时在重构前后都运行测试，至少在重构后运行。
## 允许的重构示例
- 抽取重复 mapper 逻辑。
- 为清晰性重命名 private 符号。
- 仅在归属已记录时，将代码移动到既有 shared module。
- 在不改变渲染行为的前提下简化 UI State。
- 用项目已有 helper 替代重复的本地 helper。
- 无外部调用方时将 `public` 收紧为 `internal` 或 `private`。
- 按 `.ai/project/references/package-structure.md` 把文件移动到正确的 feature root 或层。
## 分包重构

1. 分包迁移与行为改动分开提交。
2. 一次只迁移一个 feature，不要整仓一次性迁移。
3. 先移动文件并保持类名不变，再修复 import。
4. 把对外符号收敛到 `api` 层，其余标记 `internal`。
5. 拆模块前先清除跨 feature 的实现 import。
6. 每迁移完一个 feature 就更新 `module-map.md` 并跑完整验证。

## 停止条件


- New public API / 新 public API
- 新模块依赖
- 依赖升级
- 数据库或网络契约变化
- 跨 ownership boundary 的大规模文件移动
- 未被要求的行为变化

## 检查项
- 行为保持不变，或每个行为变化都被明确要求。
- public contract 保持兼容。
- 测试、快照或手动验证覆盖受影响行为。
- 没有无关格式化噪音。
