# 硬执行层：rules 是软约束，hooks / CI 才作数

本文件定义 AIWorkflow 的**第三层落地机制**。前两层是 `.ai/rules/`（写什么）与 `.ai/skills/`（怎么做）；本层回答：**谁来保证真的做了**。

## 1. 为什么需要这一层

AI 读到一条规则不等于会执行——上下文一长、任务一急，规则就会被"想起来才用"。外部实践的共识是把"必须自动发生"的事从文本约束升级为可执行检查点：Stripe 的 blueprint 在每个 agentic 动作之间放确定性检查点，美团的 Pre-PR 预审承接 AI 提速后的评审瓶颈，Claude Code 的五层 harness 把 hooks 放在 rules 之上。

> 判据：**漏做会造成错误产出 → 必须做成硬检查；漏做只是风格不佳 → 留在 rules 里当软约束。**

## 2. 边界：什么进 `.ai/`，什么进目标项目

| 内容 | 归属 | 理由 |
| --- | --- | --- |
| 检查项的**定义**（哪些门禁、证据层级、signoff 字段） | `.ai/` 内核 | 与具体 CI 供应商、语言无关 |
| 检查项的**执行**（hook 脚本、CI job、pre-commit、Pre-PR 机器人） | 目标项目 | 绑定具体仓库的工具链与权限，放进 `.ai/` 会破坏跨工具可移植 |
| 各栈的**门禁执行清单** | 对应 pack | Android 的 `@Keep` / Lint；backend 的迁移/契约；web 的 a11y / bundle |
| 项目特有的**命令与阈值** | 项目区（见 ADR `template-vs-project-content.md`） | 每项目不同，模板升级不得覆盖 |

## 3. 五类检查点（按优先级落地）

| # | 检查点 | 时机 | 失败后果 | 归属 |
| --- | --- | --- | --- | --- |
| 1 | 格式 / lint / 类型检查 | 提交前（hook）+ CI | 阻断提交 | 项目 |
| 2 | 规格与 scope 存在性 | Complex / 跨栈任务开始前 | 阻断进入实现 | `.ai/` 定义 + 项目执行 |
| 3 | 契约校验（schema / consumer-driven contract） | 跨栈 PR | 阻断合并 | 内核定义 + pack 执行 |
| 4 | 测试（单元 / 集成 / 回归 / E2E，按 `verification_level`） | CI | 阻断合并 | 项目 |
| 5 | 项目事实回写（`.ai/references/*` + `last_verified`） | PR checklist | 阻断签收 | `.ai/` 定义 + 项目执行 |

检查点的证据必须落到可对比的工件上（命令输出、测试报告、契约校验结果），不接受"我跑过了"的口头陈述——与 `.ai/references/verification-standard.md` 的 `Reasoning ≠ Evidence` 一致。

## 4. 接入步骤（每个目标项目做一次）

1. 在目标项目根目录建 `pre-commit` / `pre-push` hook 或 CI workflow，调用项目实际的 lint / test 命令。
2. 把第 3 节的五类检查项映射为该项目现有的 job；没有对应工具的项先记入待办，不要伪造通过。
3. 跨栈项目额外接上契约校验 job（阶段 A 骨架即应通过）。
4. 在 PR 模板中加入"项目事实回写"勾选框（对应第 5 类检查点）。
5. 每次模板升级后复核本文件的检查项定义是否变化，但**不要覆盖项目侧的执行配置**。

## 5. 反模式

- 把 CI 供应商专属脚本写进 `.ai/`——模板仓库将不再跨工具通用。
- 只写规则不接检查点——`verification-standard.md` 的门禁会退化成文本。
- 检查点只做"报告"不做"阻断"——漏做仍能合并，等于没有。
- 让 AI 自评"我通过检查了"——证据必须来自实际命令输出。

## 相关文件

- `.ai/references/verification-standard.md` — 证据层级与 DoD
- `.ai/references/orchestration-contract.md` — Gate checklist
- `.ai/skills/kernel/api-contract-first/SKILL.md` — 跨栈契约检查项
- `.ai/docs/proposals/template-vs-project-content.md` — 模板区 / 项目区边界
