# 反模式与人工审批

本文件规定**不要做什么**，以及**哪些操作必须留给人**。与 `.ai/references/task-router.md` 配套使用。

## 1. 反模式清单

| 反模式 | 问题 | 对策 |
| --- | --- | --- |
| 所有任务都走 Complex / 完整编排 | Too much ceremony、慢、context overhead | 先跑 Task Router，Simple 走直接执行 |
| 所有任务都直接 coding | Wrong assumptions、漏需求、回归 | 至少 Inspect 后再改；歧义先澄清 |
| 所有任务都写 OpenSpec | Documentation overhead、低 ROI | 只在行为重要 / 长期维护 / 长任务 / 多人协作时用 |
| Load All Skills | Context pollution、指令冲突、token 成本高 | 按需加载：Task → 识别能力 → 加载相关技能 |
| AI 自己宣布成功 | `Reasoning ≠ Evidence` | 必须给出 Test/Build 证据，见 `verification-standard.md` |
| 看到 stacktrace 就猜原因直接改 | 修错根因、引入新 bug | 走复现 → 收集证据 → 定位根因 → 回归测试 |
| 直接重写模块 | 破坏既有约定、隐性依赖 | Inspect Before Modify、Prefer Existing Patterns、Minimal Change |
| 为"以后可能复用"提前抽象 | 过度设计、伪解耦 | 共享下沉遵循 Rule of Three（≥3 个调用方才下沉） |
| 模型自评能力并据此决定监督级别 | 循环信任；高估自己的模型会主动降低自身门禁 | 只读档不自评，评级来自 `probe` / `declaration` / 榜单先验（`model-capability.md` 第 0 节） |
| 用可信度平均值决定监督级别 | 强项掩盖弱项，而弱轴恰是本任务要害 | `trust = min(stressed_axes)`，不用平均 |
| 把模型榜单当结论 | 榜单只覆盖六轴中的三条，且多为自报 | 榜单封顶 `medium`，且只作先验 |
| 用绝对分数阈值折算榜单 | 基准逐年通胀，阈值会随时间失效 | 用当场算出的百分位 |
| 因为"模型很强"就放宽人工审批 | 可信度被当成解锁不可逆操作的钥匙 | 硬地板：7 项审批与 stop condition 至少 OV2 |
| 源抓取失败时手工"补"数值 | 伪造证据，污染整条证据链 | 如实记 `failed`，保留上次 catalog 与 `default_trust: low` |

## 2. 最小变更原则

优先 `smallest correct change`，而不是 `largest clean rewrite`，尤其是 brownfield project（存量项目）。

```text
Understand → Inspect → Locate → Change
```

- **Inspect Before Modify**：禁止「用户说修复问题 → Agent 直接重写模块」。
- **Prefer Existing Patterns**：项目已有 Repository / Factory / UseCase / ViewModel / JNI wrapper / CMake helper / CI script，优先复用。
- **Brownfield 先考古**：存量项目第一步通常不是 coding，而是 archaeology——识别 Hidden Dependency、Legacy Convention、Implicit Contract、Generated Code、Build Script Coupling、CI Assumptions。

## 3. Human-in-the-loop 人工审批清单

AI Agent 不应无限自主。以下操作**必须先 Agent Prepare + Agent Verify，再由 Human Approve，最后 Agent Execute**：

```text
[ ] Production Deployment        # 生产部署
[ ] Database Migration           # 数据库迁移
[ ] Credential Rotation          # 密钥轮换
[ ] Security Policy Change       # 安全策略变更
[ ] Destructive Operation        # 破坏性操作
[ ] Release                      # 发版
[ ] Public API Breaking Change   # 公共 API 破坏性变更
```

> 与 `AGENTS.md` 的 stop condition 互补：stop condition 管**代码结构**层面（public API、跨 feature 依赖、`:core:*` 下沉、schema/route/DI 变更）；本清单管**运行环境**层面（部署、迁移、密钥、发布）。

## 4. Git 与工作区安全

推荐节奏：`feature branch → small commits → tests → review → merge`。

AI Agent 不得随意执行（除非用户明确授权）：

```text
git reset --hard
git push --force
删除大量文件
修改 unrelated code
回滚不是自己做的改动
```

- 工作区可能已有用户改动：编辑可能已修改的文件前，先检查改动。
- 未经用户要求，不主动 stage / commit / 建分支 / push。
- 提交信息遵循 Conventional Commits：`<type>(<scope>): <subject>`。

## 5. CI/CD 改动附加规则

改 CI/CD 时：

```text
[ ] Understand trigger condition
[ ] Check environment variables
[ ] Check credentials
[ ] Check target job
[ ] Test with dry-run if possible
[ ] Avoid production trigger
[ ] Verify logs
```

CI/CD 任务通常属于 Normal / Complex——涉及 Automation Risk、Environment Risk、Credential Risk、Release Risk。

## 相关文件

- `.ai/references/task-router.md` — 分流与风险分级。
- `.ai/references/model-capability.md` — 执行者能力、监督级别与棘轮规则。
- `.ai/references/verification-standard.md` — 证据层级与 DoD。
- `AGENTS.md` — 硬约束、stop condition、Git 与工作区安全。
