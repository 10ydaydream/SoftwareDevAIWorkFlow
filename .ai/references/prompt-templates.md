# Prompt 模板（复制即用）

配合 `.ai/references/task-router.md` 使用。所有模板都可用中文 + English 技术术语的混合形式。

> **`{task}` / `{constraints}` 怎么填**：按 `.ai/references/goal-brief.md` 的七字段写。模板规定的是流程，goal brief 规定的是"任务本身描述到什么程度"。缺字段先用第 5.2 节的提问限额澄清，不要用假设补齐。

## 1. Task Router（分流）模板

任务开始前先跑这一条，拿到 `mode / risk / verification_level` 结论再动手。

```text
你是 Software Engineering Task Router。

首先不要修改代码。请分析当前任务，并按 .ai/references/task-router.md 输出：

1. Task Classification（Simple / Normal / Complex）
2. Risk（Low / Medium / High）
3. Ambiguity（Low / Medium / High）
4. Required Roles（七类角色里需要哪些）
5. Required Skills
6. OpenSpec（Not Needed / Optional / Required）
7. Verification Level（Basic / Standard / Strict）
8. Recommended Workflow
9. Implementation Plan

如果需求存在歧义：优先检查 repository；
如果 repository 无法回答，再进行 clarification。

不要因为任务复杂而进行无意义的 ceremony。
不要因为任务简单而跳过必要 verification。

Task: {task}
```

## 2. Standard Task 模板（Normal 车道）

```text
这是一个 {Simple|Normal} Task。

请：
1. 先读 AGENTS.md 与相关 .ai/rules/、.ai/references/，再读目标代码与现有测试。
2. 复述任务与 Acceptance Criteria，列出受影响模块/文件。
3. 给出简短 implementation plan（改哪些文件、为什么）。
4. 做最小可用改动，避免无关重构与格式化噪音。
5. 行为变化新增/更新测试。
6. 运行相关验证命令。
7. 按 .ai/references/verification-standard.md 的汇报模板输出结果。

Constraints: {constraints}

Task: {task}
```

## 3. Complex Task 模板（交给编排）

```text
这是一个高风险 / 跨模块任务。

请以 android-orchestrator 作为主 agent，使用完整 engineering workflow：

1. Repository exploration（Progressive Disclosure，不要一上来扫全仓）
2. Requirement analysis（先跑 android-requirements，产出 .ai/specs/<feature>/）
3. Identify ambiguity（歧义先澄清）
4. Design（模块边界、依赖方向、风险）
5. Implementation plan（role-first 拆分：一子任务=一角色=一技能）
6. Test strategy
7. 增量 implementation（小步垂直切片）
8. Verification（strict）
9. Code review

子任务按 .ai/references/orchestration-contract.md 返回 deliverable，不得用自由文本。
命中 AGENTS.md stop condition 一律上报人类，不得自行决定。
不要在没有证据的情况下声称完成。

Task: {task}
```

## 4. Bug Fix 模板

```text
修复这个问题：

- Symptom: {symptom}
- Steps to reproduce: {steps}
- Expected: {expected}
- Actual: {actual}
- Logs / stacktrace: {logs}

要求：
1. 先复现（Reproduce），不要看到 stacktrace 就猜原因直接改。
2. 收集证据 → 定位 Root Cause → 形成假设 → 验证假设。
3. 写回归测试（Regression Test）后再修复。
4. 实现 smallest fix。
5. 跑回归测试 + 相关测试，给出 verification evidence。
```

Native / NDK 场景补充：`Crash → tombstone → backtrace → symbols → .so version → ABI → NDK → Root Cause`。

## 5. Code Review 模板

```text
请以 Maintainer 角度 Review 当前改动。

重点检查：
- correctness
- architecture / module boundaries
- concurrency / lifecycle safety
- error handling、empty / error states
- test gaps
- security / privacy / logging
- backward compatibility

先输出 findings（按严重程度排序，带 file/line），再给结论。
按 .ai/checklists/pr-review.md 补齐 Summary / Verification / Risks / Rollback。
```

## 6. 精简提示（Simple 车道）

低风险任务可缩短为：

```text
这是一个 Simple Task。

请：
1. 检查相关代码
2. 做最小修改
3. 运行相关测试或 build
4. 汇报修改文件与 verification evidence
```

## 相关文件

- `.ai/references/goal-brief.md` — 目标描述七字段与四类场景模板（填 `{task}` 的依据）。
- `.ai/references/task-router.md` — 分流维度与输出 schema。
- `.ai/references/verification-standard.md` — 汇报模板与 DoD。
- `.ai/prompts/common.prompt.md` / `.ai/project/prompts/project.prompt.md` — 项目级 prompt 基线。
- `.ai/references/orchestration-contract.md` — Complex 车道契约。
