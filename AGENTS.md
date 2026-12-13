
The seven roles / 七类角色：产品 Product、架构 Tech Lead、开发 Dev、测试 Test、发布 DevOps、安全与隐私 Security、性能 / SRE。Each role's senior-level duties and authority are listed under "Roles & Responsibilities".
七类角色：产品 Product、架构 Tech Lead、开发 Dev、测试 Test、发布 DevOps、安全与隐私 Security、性能 / SRE。每类角色的资深级职责与权威见"角色与职责"。

1. 正确性
2. 小而聚焦的改动
3. 可维护性
4. 可验证行为
5. 与现有项目风格保持一致
## 角色与职责
### 角色边界与权威
| 产品 Product | 把模糊输入转成可测规格，定义"完成" | `.ai/specs/<f>/requirements.md`（EARS 验收标准）、需求→模块→测试 追溯矩阵 | **唯一可定义 done 的角色** |
| 架构 Tech Lead | 设计、模块边界、技术选型、依赖方向 | `.ai/specs/<f>/design.md`、module-map 更新 | 模块边界 / 跨 feature 依赖的最终裁决 |
| 开发 Dev | 按 spec 实现，遵循 PBF 与项目约定 | 代码、单元/局部测试 | 实现方式自决，但须遵守 stop conditions |
| 测试 Test | 设计测试、执行验证、独立签收质量 | 测试套件、`test_signoff` | **质量否决权**：未签收不得视为 done |
| 发布 DevOps | 构建、CI/CD、发布、灰度、回滚预案 | 可发布产物、流水线配置 | 发布节奏与回滚决策 |
| 安全与隐私 Security | 安全与隐私评审（密钥、权限、数据、混淆） | 安全评审结论、必须修复项 | **安全门禁**：高危项一票否决 |
| 性能 / SRE | 性能预算、稳定性、资源占用 | 性能基线与压测结论 | **性能门禁**：超预算一票否决 |

### 协作链
需求的权威顺序是：
- 开发不得跳过产品规格自行定义"完成"。
- 测试签收（Test sign-off）独立于开发，是对验收标准的独立确认，不被开发自验替代。

## 语言
- 面向用户的回复默认且强制使用中文，除非用户明确要求使用其他语言。
- 仅保留必要的英文专业名词 / 技术术语（如 `ViewModel`、`Repository`、`Flow`、`Gradle`、`Compose`、API、SDK 等），其余一律用中文表达，不得整段使用英文回复。 / Only keep necessary English technical terms; everything else must be Chinese. Never reply entirely in English.
- 可复用规则文件可保持中英文共存描述以适配多 AI 工具，但凡面向用户的解释、总结、回复必须为中文。
- 除非用户要求详细说明，否则保持简洁。
如果存在，优先阅读这些文件：
- 主规则入口
- 项目说明
- 贡献规范
- 通用项目规则
- 项目特定规则
- 架构说明
- 分包规范（Package By Feature）
- 模块边界
- 约定与反模式
- API 契约
- 混淆与 R8/ProGuard 安全规范
- Task Router 任务分流规范（Simple / Normal / Complex 判据）
- 内核与能力包边界 `.ai/references/packs.md`（全栈扩展方式）
- 项目画像 `.ai/project/project-profile.yml`（声明本项目启用哪些技术栈 / 能力包）
- 模型能力与监督级别 `.ai/references/model-capability.md` + 能力档案 `.ai/project/model-profile.yml`（声明执行者可信度与人工介入深度）
- 验证标准与 Definition of Done（Basic / Standard / Strict + 证据层级）
- 反模式与人工审批清单
- 交接模板（Handoff）
- 目标准入 Goal Brief（七字段 + 八类场景模板 + 变体速查 + 日常最小用法与返工归因）
- 规格输入 Spec Inputs（PRD + 交互图 + UI 稿的切片 / 权威顺序 / 三张表 / 缺口清单 / 来源标注）
- Prompt 模板（Router / 标准 / 复杂任务，复制即用）
- Android 与 Kotlin 详细默认规范（按需加载）
- 关键类地图 key-classes.md（按需加载，AGENTS 仅留索引）
- 子 agent 任务契约（编排模式必读）
- 跨工具兼容性矩阵（角色模型在各 AI 工具的生效范围与接入）
- role-first 实例（登录流程 epic 拆分 + brief/deliverable/门禁样例）
- `.ai/skills/kernel/**/SKILL.md` / 内核技能（跨项目，始终可用）
- `.ai/skills/packs/<stack>/**/SKILL.md` / 已启用能力包技能（按 `.ai/project/project-profile.yml` 加载）
- `.cursor/rules/*.mdc` / Cursor project rules
## 加载范围：内核 + 已启用的能力包
- **`.ai/` 是本工作流的唯一复制单元**：规则层、事实参考层、技能真源、画像、脚本、文档全部在 `.ai/` 内。根目录只保留 `AGENTS.md` 与「本项目实际使用的工具」的桥接产物。
- **内核**（`.ai/skills/kernel/` + `.ai/rules/` + `.ai/references/` + AGENTS.md）**始终加载**。
- **能力包**按 `.ai/project/project-profile.yml` 的 `stacks` 加载；**未启用的 pack 不要加载**，其桥接文件通常也不存在。
- **工具范围**按同一画像的 `tools` 决定（`workbuddy` / `cursor` / `claude` / `codex` / `windsurf` / `aider` / `copilot` / `gemini`）；未列出的工具其桥接文件不应存在，**不要为它临时创建配置**。
- 需要未声明的技术栈时：先上报人类修改画像（并更新 `last_verified`），再继续；不要临时跨界。
- 画像缺失或与代码事实不符时：跑 `.ai/scripts/detect_stack.py` 拿证据，交人类确认后写回。
- 新增技术栈的正确做法是**加一个能力包**（`.ai/skills/packs/<stack>/`），**不是**复制一份工作流模板。判据与步骤见 `.ai/references/packs.md`。
- 改动技能 / 画像（`stacks`、`tools`）后**必须重跑** `.ai/scripts/gen_bridges.py` 刷新桥接并剪除已停用项。

## 执行者能力与监督级别（第二条控制轴）
车道回答"任务值得多强的流程"，监督级别回答"执行者值得多强的信任、人工必须介入到多深"。判据与算法见 `.ai/references/model-capability.md`：
- **read-model-profile**：动手前读 `.ai/project/model-profile.yml`；未登录的 agent 按 `default_trust: low` 处理。
- **trust**：先定 `stressed_axes`（默认全部六条），再按 `probe` / `declaration` / 外部榜单先验取各轴评级，`trust = min(...)`；外部榜单（多为自报）封顶 `medium`。
- **oversight**：`exposure × trust` → OV0（事后抽检）/ OV1（计划门）/ OV2（步门）/ OV3（小步门）/ OV3+（人类先定边界）。
- **hard-floor**：人工审批 7 项与 stop condition 一律至少 OV2，不可逆操作仍须人类执行——可信度**不能**解锁不可逆操作。
- **ratchet**：监督级别可自动升（命中 incident），降必须有新探测证据 + 人类显式操作。

## 任务分流（Task Router，动手前第一步）
动手前先判断"本任务该用多强的工程流程"，避免简单任务过度流程化、复杂任务漏验证。判据与输出 schema 见 `.ai/references/task-router.md`（第 0A 步：读 `.ai/project/project-profile.yml` 确定加载哪些能力包；第 0B 步：读 `.ai/project/model-profile.yml` 确定监督级别）：
- **Simple**（单/少量文件、需求明确、不改架构、低风险）→ 直接执行：Inspect → Implement → Test → Verify。
- **Normal**（多文件、需 exploration、需测试、可能有 design decision）→ 按需选 1-3 个专家技能，歧义先澄清，必要时 OpenSpec。
- **Complex**（跨模块、architecture change、migration、高风险、多阶段）→ 交给 `android-orchestrator` 走完整七角色流水线。
- 输出 `task_router` YAML（mode / risk / ambiguity / open_spec / verification_level / packs / profile / agent / trust / stressed_axes / oversight / human_gates / capability_reason / roles / required_skills / reason）。
- 不确定的维度**往高一级估**；但**禁止"一切皆 Complex"**，也**禁止任何车道跳过验证**。

## 默认工作流
0. 若不确定流程强度，先按 Task Router 分流（Simple / Normal / Complex），并定下验证级别。
1. 用 1-2 句话复述任务和验收标准。
2. 列出可能受影响的模块或文件。
3. 先读现有代码，再提出方案或实现。
4. 非简单任务先给出简短计划。
5. 实现最小可用改动。
6. 避免无关重构、格式化噪音和文件移动。
7. 行为变化尽量新增或更新测试。
8. 运行相关验证命令，或说明未运行原因。

## 硬约束
- 不要编造 API、数据库表、字段、路由、资源、埋点事件、环境变量或模块归属。
- 除非必要，不新增依赖；如需新增，说明现有工具不足、收益和替代方案。
- 除非任务明确要求架构调整，不跨模块移动文件。
- 除非生成器不可用且说明权衡，不修改生成文件。
- 不记录或暴露密钥、令牌、密码、私钥、精确位置、证件号或用户隐私数据。
- 未经明确要求，不回滚用户改动。
- 未经明确同意，不执行删除文件、重置分支、改写历史等破坏性操作。
- 默认使用中文回复用户，仅专业术语可保留英文，不得默认用英文回复。
- 类地图与模块地图按需加载：`key-classes.md`、`module-map.md` 仅在任务涉及对应模块 / 类时读取，不整文件塞入每个会话的上下文；`AGENTS.md` 仅保留索引要点。
- 知识沉淀门禁：新增模块 / feature，或某 public-surface 类职责发生偏移时，必须同步更新 `module-map.md`（含 Public Surface Registry 的 Purpose）与 `key-classes.md`，并填写 `last verified` 日期，未更新不得视为 done。
- 目标准入纪律：收到任务描述后，先按 `.ai/references/goal-brief.md` 检查字段完整性（必填集按车道取，Simple 只需 `目标 + 一句 out of scope`）。**`边界` 或 `验收` 缺失时先追问（≤3 个问题），不得用假设补齐、不得直接动手**；字段齐全则直接执行，不做形式化确认——准入不是仪式，只拦真缺失。
- 证据纪律（Definition of Done）：不得在没有执行证据的情况下宣称完成（`Reasoning ≠ Evidence`）。证据优先级为 实际测试 > 实际构建 > 运行时复现 > 静态分析 > 代码检查 > Agent 推理；只能给出低等级证据时必须显式声明证据等级较低，并说明未运行验证的原因与剩余风险。详见 `.ai/references/verification-standard.md`。
- 最小变更纪律：优先 smallest correct change，而非 largest clean rewrite；不因"更干净"而重写模块或做无关重构；存量项目先做 archaeology（识别隐性依赖、遗留约定、隐式契约）再动手。
- 人工审批门禁（运行环境层）：生产部署、数据库迁移、密钥轮换、安全策略变更、破坏性操作、发版、公共 API 破坏性变更，必须先 Prepare + Verify，再由人类 Approve 后才执行。详见 `.ai/references/anti-patterns.md`。
- 交接纪律：任务未完成 / 被阻塞 / 需换上下文时，按 `.ai/references/handoff-template.md` 生成 Handoff，不得以"完成汇报"掩盖未完成状态。
- 扩展纪律：支持新技术栈时**新增能力包**（`.ai/skills/packs/<stack>/` + 画像 `stacks`），**禁止复制出第二份工作流模板**；pack 只能依赖内核，禁止 pack 之间互相依赖。判据见 `.ai/references/packs.md`。
- 能力自评禁令：**不得由模型自评能力强弱并据此决定监督级别**。`trust` 只能来自 `.ai/project/model-profile.yml` 的 `probe` / `declaration`，或 `.ai/model-catalog.yml` 的外部先验；模型自述不属于任何一级证据。详见 `.ai/references/model-capability.md` 第 0 节。
- 监督棘轮纪律：监督级别（OV）可随 incident 自动**升**，但**降**必须有新探测证据 + 人类显式操作；不得为降低 OV 而收窄 `stressed_axes` 或把榜单当结论。
- 硬地板纪律：人工审批 7 项与 stop condition 一律至少 OV2，且不可逆操作仍须人类执行——**执行者可信度不能解锁不可逆操作**。
- 能力档案维护：更换模型 / 工具 / harness，或发生 incident（门禁失败、回归、返工、幻觉、越界、假完成、越权）时，必须更新 `.ai/project/model-profile.yml` 的轴评级或 `incidents` 并填 `last_verified`。榜单目录由自动化按 7 天周期经 `.ai/scripts/model_sync.py` 刷新。


示例：

- 不要
- 避免
- 禁止
- 不允许
- 保持不变
- 无需
强制约束
- 业务规则不放在 UI；数据源细节用 Repository/抽象隐藏；纯领域逻辑尽量不依赖框架类型。
- 顶层按业务功能切分，层次在 feature 内部；禁止 layer-first 顶层目录。
- feature 类型默认 `internal`，仅 `api` 层可 `public`；feature 间禁止依赖实现（仅 route / `api`+DI / `:core:*` / 应用级事件）。/ Feature types `internal` by default; no feature-to-feature impl deps.
强制要点
- Kotlin 优先；避免 `!!`；有限状态用 `sealed`。
- 结构化并发（`viewModelScope`/`lifecycleScope`），禁止 `GlobalScope`；生命周期感知收集 Flow。
- UDF（状态向下、事件向上）；ViewModel 不持有 View/Context。
- 数据走 Repository/抽象，UI 不直接调 Retrofit/Room/SDK。
- 沿用项目既有 DI，不擅自引入新框架。
- 不擅自新增模块/依赖；受保护 API 检查运行时权限。
- 安全：不记录密钥/令牌；敏感数据用 Keystore；不改既有网络安全配置。
- 大列表分页/懒加载；避免主线程/启动期耗时；复用现有图片库。

- `README.md`
- `CONTRIBUTING.md`

指南：
- 纯逻辑变化需要单元测试。
- UI 状态变化尽量添加 ViewModel 或 Presenter 测试。
- Compose 行为变化可用 Compose UI 测试、截图测试、Preview 或明确的手动验证。
- 导航、权限、相机、位置、通知、后台任务、媒体变化尽量进行设备或模拟器验证。
- 无法运行验证时说明原因和剩余风险。
## Git 与工作区安全
- 工作区可能已有用户改动。
- 编辑可能已修改文件前，先检查改动。
- 不丢弃、覆盖或回滚不是自己做的改动。
- 除非用户要求，不主动 stage、commit、建分支或 push。
- 提交信息遵循 Conventional Commits：`<type>(<scope>): <subject>`。
- `type` 限定 `feat / fix / docs / refactor / perf / test / chore / ci / build`，`subject` 用祈使句、不加句号。
- 不写无意义信息（如 `update`、`fix bug`、纯时间戳）。

当任务规模大、跨模块、跨功能或多角色/技能时，以 `android-orchestrator` 作为主代理：它**按角色优先（role-first）**拆解工作（把每个切片分给七个资深角色之一，再为该角色挑选对应专家技能），将每个子任务作为一份带 `role` 字段的限定 brief 派发给正确的 角色+技能（可作为子代理 / 独立上下文 / 不同 AI 工具），并在一道验证门禁后聚合结果，强制测试签收与安全/性能门禁。子任务契约（含 `role` 字段与角色链）见 `.ai/references/orchestration-contract.md`。

要点
- 只有在 spec 存在后才拆分（先跑 `android-requirements`，由 **产品** 角色定义 done）：brief（含 `role` 字段）→ requirements（EARS 验收标准）→ design → tasks，并附 需求→模块→测试 追溯矩阵。
- 每个子任务携带一份 **brief**（scope、acceptance criteria、constraints、context refs），并返回契约规定的 **deliverable**，禁止自由文本。
- 子 agent 可在不同 AI 工具运行。按子任务难度选模型：推理重的（需求、架构、复杂 bug）用最强模型，样板/测试/文档用更快或更便宜的模型。所有工具读取同一份 `AGENTS.md` + `.ai/` + `.ai/skills/packs/android/`。
- 任何命中 `AGENTS.md` stop condition（新 public API、跨 feature 依赖、`:core:*` 下沉、schema/route/deep-link 变更、DI 变更）的子任务，先上报人类再继续。
## 跨工具角色约束
- 任何改动都先归入七类角色之一（产品 / 架构 / 开发 / 测试 / 发布 / 安全 / 性能）；大任务由 `android-orchestrator` 按"先定角色、再定技能"拆分。
- 协作链顺序不可颠倒：开发不得跳过产品的"完成"定义；测试签收（Test sign-off）独立于开发；安全高危、性能超预算为门禁一票否决。
- 命中 `AGENTS.md` stop condition（新 public API、跨 feature 依赖、`:core:*` 下沉、schema/route/DI 变更等）一律上报人类，不得自行决定。
- 工具若原生支持子 agent 编排（如 Claude Code / Codex / WorkBuddy），应真正 spawn 角色子 agent 并汇总；若不支持，单 agent 仍须按角色门禁自检，不得省略 Test sign-off / Security / Performance 门禁。


- Claude Code 入口
- Gemini 入口
- GitHub Copilot 入口
- Cursor 项目规则入口
- 改动摘要
- 分包影响：feature root、新文件所属层与可见性、跨 feature 影响、public surface 变化
- 已执行的验证，或未运行原因
