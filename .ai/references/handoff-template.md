# Handoff 交接模板

任务**未完成**、被阻塞、或需要换上下文 / 换 agent / 换工具继续时，使用本模板生成 `Handoff.md`（放在任务工作目录或 `.ai/specs/<feature>/` 下）。

目的：让下一个 agent 快速恢复 context，不必重读全部历史对话。

> 区别：任务**完成**写完成汇报（见 `verification-standard.md` 第 5 节）；任务**未完成**写 Handoff。

## 何时生成

- 任务跨会话、跨工具、跨人推进。
- 被 stop condition / 人工审批 / 外部依赖阻塞。
- 命中 context 上限或需要更换模型继续。

## 模板

```md
# Handoff

## Goal
{本任务的目标与验收标准（引用 .ai/specs/<feature>/ 或 issue）}

## Completed
- {已完成的部分，含产物路径}

## Remaining
- {未完成的步骤，按优先级}

## Decisions
- {已做出的关键决策与理由（含被否掉的方案）}

## Changed Files
- {已改动的文件清单}

## Tests
- {已运行的验证 + 结果；未运行的说明原因}

## Known Issues
- {已知问题、风险、技术债}

## Next Step
- {下一步具体动作（可直接执行的那种）}
```

## 硬约束

- **不编造进度**：Completed / Remaining 必须与实际 diff 和验证结果一致。
- 引用文件用**相对路径**，确保下一个 agent 能直接打开。
- 未运行验证必须写 `not_run_reason`，不得留空。
- 命中 stop condition 的未决项必须写进 Known Issues / Next Step，标注「需人类决策」。

## 相关文件

- `.ai/references/orchestration-contract.md` — Complex 车道子 agent 的 deliverable / report。
- `.ai/references/verification-standard.md` — 完成时的汇报模板。
- `.ai/skills/kernel/learning/SKILL.md` — 任务闭环后把决策沉淀回项目文档。
