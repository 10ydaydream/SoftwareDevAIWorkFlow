# 验证标准与 Definition of Done

本文件定义「怎么算做完了」。核心纪律：**AI 不得在没有证据的情况下宣称完成**（`Reasoning ≠ Evidence`）。

验证强度由 `.ai/references/task-router.md` 的 `verification_level` 决定：`basic` / `standard` / `strict`。

## 1. 三级验证强度

| 级别 | 对应车道 | 必须执行 |
| --- | --- | --- |
| **Basic** | Simple | Diff inspection（自查改动）、编译 / build |
| **Standard** | Normal | 单元测试、build、相关集成测试 |
| **Strict** | Complex | 单元测试、集成测试、E2E / 验收、build、产物检查（APK/AAB/ELF 等）、回归验证 |

> 不是所有任务都要 TDD。采用 **Risk-driven Testing**：风险越高，流程越强。

## 2. Risk-driven Testing

| 风险 | 流程 |
| --- | --- |
| Low | Compile → Targeted Test |
| Medium | Unit Test → Integration Test → Build |
| High | TDD → Unit Test → Integration Test → Regression Test → E2E |

- **高风险 behavior 才用 TDD**：如"retry 不能超过 3 次"，先写 `test_retry_stops_at_max_attempts()` 再实现。
- 低风险改动（改文案、调属性）不强制先写测试，但**必须至少编译通过并自查 diff**。

## 3. Evidence Hierarchy 证据层级

验证证据按可信度排序，**越靠上越优先**：

```text
Actual Test Result        ← 最可信
      ↓
Actual Build Result
      ↓
Runtime Reproduction
      ↓
Static Analysis
      ↓
Code Inspection
      ↓
Agent Reasoning           ← 最不可信，不能单独作为证据
```

- 能用测试证明的，不要用"代码看起来对了"证明。
- 只能给出代码检查或推理时，必须**显式声明证据等级较低**，并说明未运行验证的原因与剩余风险。

## 4. Definition of Done 清单

一个任务只有满足以下条件才算 Done：

```text
[ ] Requirement satisfied          # 验收标准逐条满足
[ ] Scope respected                # 未越界改动无关文件
[ ] Code implemented
[ ] Relevant tests passed          # 按 verification_level 规定的层级
[ ] Build passed
[ ] No obvious regression
[ ] Diff reviewed
[ ] Documentation updated if needed   # 含 .ai/references/* 与 .ai/specs/
[ ] Verification evidence available   # 可复现的命令与输出
```

- Simple 车道可精简前三项之外的形式化，但「Diff reviewed + Build passed + 证据」不可省。
- Complex 车道还须叠加 `orchestration-contract.md` 的 Gate checklist（Test sign-off / Security / Performance）。
- **监督级别（oversight）叠加上去**：`verification_level` 决定验证**强度**，`oversight` 决定人工**介入方式**，两者独立。OV≥2 时「Verification evidence available」必须落到文件（可复现的命令与输出），不能只在对话里声明；OV3 时每一步各自满足一遍本清单，而不是整任务末尾满足一次。见 `.ai/references/model-capability.md`。

## 5. 统一汇报模板

所有车道的完成汇报统一为：

```md
## Summary
Implemented ...

## Changed Files
- ...

## Design Decisions
- ...

## Tests
- test_x: PASS

## Build
- assembleDebug: PASS

## Verification Evidence
- {命令 + 结果}

## Risks / Known Issues
- ...

## Next Steps
- ...
```

简版（Simple 车道至少给出）：

```text
Changed:
- {file}

Verification:
- {command}: PASS / {未运行原因}

Result:
- {具体变化}
```

## 6. 未完成时：交接

任务未完成、或被阻塞需要换上下文/换 agent 时，不写"完成汇报"，改写 Handoff。模板见 `.ai/references/handoff-template.md`。

## 相关文件

- `.ai/references/task-router.md` — 由分流决定验证级别。
- `.ai/references/handoff-template.md` — 未完成时的交接工件。
- `.ai/references/orchestration-contract.md` — Complex 车道的 Gate checklist。
- `.ai/checklists/self-review.md` / `.ai/checklists/pr-review.md` — 交付前对照清单。
