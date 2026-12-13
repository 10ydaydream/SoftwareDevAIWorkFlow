# AIWorkflow 架构决策记录：MVI 设为默认范式 + 架构自动检测（已落地）

> 本文是 AIWorkflow 的**架构决策记录（ADR）**，记录"模块化 + MVI + 极致单一职责"目标的体检结论、决策与落地映射。
> 体检依据：实测读取了 `AIWorkflow` 的 `AGENTS.md`、`.ai/references/{architecture,package-structure,module-map,conventions,key-classes,orchestration-contract}.md`、`.ai/project/prompts/project.prompt.md`、`.ai/skills/packs/android/{android-architecture,android-feature-dev,android-ui-platform}/SKILL.md` 及 WorkBuddy 薄壳。
> 落地状态：本决策已落地至 `.ai/references/*`、`.ai/project/rules/project-rules.md`、`.ai/project/prompts/project.prompt.md`、`.ai/skills/packs/android/*` 及其 WorkBuddy 薄壳，并新增自动检测脚本 `.ai/scripts/detect_arch.py`。

---

## 0. 一句话结论

当前 AIWorkflow **模块化（PBF）已经很强**，但架构范式**默认是 MVVM**（MVI 仅"复杂页可选"），与你的目标 **"模块化 + MVI + 极致单一职责"** 存在明确落差。
本方案：在保留 PBF 模块化的前提下，把 **MVI 提升为首选范式**，并通过**项目自动检测**在 MVVM / MVI 两套契约间自动切换；用 MVI 的 `Intent / Processor / Reducer / Effect` 切分来落地"极致单一职责"。

---

## 1. 当前架构体检（实测）

| 维度 | 当前实现 | 证据（文件 / 行） |
| --- | --- | --- |
| 模块化 / PBF | **强**：顶层 feature、内部分层、api/impl 拆分、Public Surface Registry、Sink Rules、Konsist/Gradle 校验 | `package-structure.md` 全篇、`module-map.md` |
| 架构范式 | **默认 MVVM + UDF + Repository**；MVI 仅"复杂页面局部可选" | `architecture.md` L7-11、L78-87 表；`android-architecture/SKILL.md` L20 |
| 状态层 | 已用 `sealed UiState / UiEvent / Effect`（MVVM 风格 `onEvent`） | `conventions.md` |
| 单一职责 | 按屏幕目录（`Route/Screen/ViewModel/Contract/component`），但 MVVM 下 ViewModel 易变胖 | `package-structure.md` L121-154 |
| 角色编排 | 七角色 role-first + orchestrator + 子任务契约 + 门禁 | `AGENTS.md`、`orchestration-contract.md` |
| 跨工具 | Claude / Gemini / Copilot / Cursor / WorkBuddy / Aider / Windsurf 全覆盖 | 根目录多入口文件 |

**结论**：模块化达标；MVI 与极致单一职责**未达成 / 未设为默认**。

---

## 2. 目标：模块化 + MVI + 极致单一职责（逐项清单）

### 2.1 模块化（已达成，维持并强化）
- [x] PBF：顶层 feature、内部分层
- [x] api/impl 拆分，feature 间只依赖 api
- [x] Public Surface Registry（单 feature ≤ 5 public）
- [x] Sink Rules（Rule of Three）
- [x] 自动化校验（Konsist / Gradle / resourcePrefix）
- [x] 删除一个功能 = 删目录 + 去注册

### 2.2 MVI（需提升为**默认 / 首选**）
每屏定义 MVI 契约：
- [ ] `XxxContract.kt`：`sealed interface XxxIntent` / `XxxState`(immutable) / `XxxEffect`(one-shot)
- [ ] `XxxProcessor`：业务编排，输入 Intent → 输出 `Result`；**无状态变更、无副作用**
- [ ] `XxxReducer`：纯函数 `(State, Result) -> State`，**唯一改 State 的地方**
- [ ] `XxxEffect`：导航 / snackbar / 权限等一次性副作用，不在 State 里
- [ ] `XxxViewModel`：薄适配层，绑定 Store、collect State、发 Intent、处理 Effect
- [ ] Store/Reducer 接线在 impl 内；api 层只暴露 Route / Entry / Provider / 最小 model

### 2.3 极致单一职责（由 MVI 天然承载）
- [ ] 一个类一个变更理由：**Intent**(用户意图) / **Processor**(业务) / **Reducer**(状态推导) / **Effect**(副作用) / **ViewModel**(接线)
- [ ] Reducer 无副作用、纯函数、可单测
- [ ] 业务逻辑不放 ViewModel / UI / Composable
- [ ] 副作用只在 Effect，不进 State 字段
- [ ] 每屏自包含目录，互不引用私有组件

---

## 3. 当前 vs 目标 差异矩阵

| 目标项 | 当前状态 | 落差 | 改造动作 |
| --- | --- | --- | --- |
| 模块化 | 已强 | 几乎无 | 维持 |
| MVI 默认 | 仅"复杂页可选" | 大 | 提升为首选，加检测 |
| Processor/Reducer 切分 | 无 | 大 | 新增契约骨架 |
| 极致单一职责 | MVVM 下 VM 易胖 | 中 | 用 MVI 切分 + 反模式约束 |
| 自动适配 MVVM/MVI | 无（靠人判断） | 大 | 加检测 + 双模执行 |
| 架构模式落档 | `project.prompt.md` 标 TBD | 中 | 检测结果写入 `project-rules.md` |

---

## 4. 自动适配方案：根据项目自动选择 MVVM / MVI

### 4.1 检测优先级（先读仓库事实，不盲目问）
1. **显式声明优先**：`project.prompt.md` 的 `Architecture style` 字段（当前 TBD）。已填 MVVM/MVI → 直接采用。
2. **自动检测**（扫描源码 / 约定）：
   - **MVI 信号**：存在 `sealed interface XxxIntent` / `XxxEffect`；ViewModel 继承 `Mvi*` / `Store` / `Reducer`；出现 `reduce(`、`processIntent`、`send(intent)`、`MviStore`、`IntentProcessor`；引入 Orbit / MVIKotlin / Uniflow / Mavericks 等。
   - **MVVM 信号**：`ViewModel` + `StateFlow<XxxUiState>` / `LiveData`，`fun onEvent(...)`；无 Intent/Effect sealed；无 `reduce`/`Store`。
3. **绿地 / 歧义**：默认采用 **MVI**（契合你的目标），并在 `project-rules.md` 记录决定；若不确定则停下向用户确认。
4. **落档**：检测结果写入 `project-rules.md` 的 `Architecture style = detected:MVI|MVVM`，后续会话直接读取，不再重复检测。

### 4.2 双模执行（同一套工作流，内部切换契约）
- **MVI 模式**：强制完整 MVI 契约（Intent / Processor / Reducer / Effect / Store）+ PBF + SRP。
- **MVVM 模式**：MVVM + UDF + Repository，施加 **"MVI-lite" 压力**逼近 SRP：sealed `UiEvent`、Effect 承载一次性副作用、业务下沉 UseCase、ViewModel 保持薄；设定"复杂度阈值"，跨过即**就地升级**为 Intent + `reduce` 的 MVI 契约（不改模块结构）。

### 4.3 对现有系统的落点（确认后实施）
| 文件 | 改造 |
| --- | --- |
| `.ai/project/references/architecture.md` | 默认从 "MVVM + UDF" 改为 "MVI 首选 / MVVM 兜底"；更新 Pattern Selection 表；新增 "Architecture Auto-Detection" 小节 + MVI 契约骨架 |
| `.ai/project/references/package-structure.md` | "Feature 内部结构" 增加 MVI 屏内文件清单（Contract / Intent / Processor / Reducer / Effect） |
| `.ai/project/references/conventions.md` | 增加 MVI 契约示例（Processor / Reducer / Effect）；新增反模式："胖 ViewModel 同时做业务与副作用" |
| `.ai/project/rules/project-rules.md` | 增加 `Architecture style = detected:...` 字段与检测约定；切换架构模式需确认（stop condition） |
| `.ai/project/prompts/project.prompt.md` | `Architecture style` 由 TBD 改为 `auto-detected (MVVM\|MVI)` + 检测说明 |
| `.ai/skills/packs/android/android-architecture/SKILL.md` + 薄壳 | 顶部加"先检测架构模式"；MVI 契约生成规则；MVVM 兜底规则 |
| `.ai/skills/packs/android/android-feature-dev/SKILL.md` + 薄壳 | 新建文件决策树增加"用哪种契约？（Intent/Processor/Reducer vs StateFlow+onEvent）" |
| `.ai/skills/packs/android/android-ui-platform/SKILL.md` | 增加 MVI 屏内 UI 只 collect State + 发 Intent、Effect 处理约定 |
| `.ai/scripts/detect_arch.py`（可选） | 参考现有 `gen_bridges.py` / `zh_primary.py`，扫描约定目录输出 `detected:MVVM\|MVI\|ambiguous` + 信号命中清单，供 Context Loading 阶段调用 |

### 4.4 关键不变量（双模共享，避免分裂成两套体系）
- PBF 模块化、Public Surface、Sink Rules、自动化校验、role-first 编排、stop conditions **完全不变**。
- 仅在"状态层契约"这一层做 MVI / MVVM 切换；分包、模块、可见性、门禁全部共用。
- 已稳定的 MVVM 老项目**不强制重写**，只施加 SRP 压力；新功能默认走 MVI。

---

## 5. 落地示例：login 屏对照两版（同一套模块化）

MVI 版（detected = MVI）：
```
feature/auth/ui/login/
├── LoginRoute.kt          # DI + collect State + 处理 Effect
├── LoginScreen.kt         # 纯渲染，发 Intent
├── LoginViewModel.kt      # 薄：绑定 Store，发 Intent，收 Effect
├── LoginContract.kt       # sealed Intent / State / Effect
├── LoginProcessor.kt      # 业务编排 → Result（挂 LoginUseCase）
├── LoginReducer.kt        # 纯 (State, Result) -> State
└── component/
```

MVVM 版（detected = MVVM，MVI-lite 压力）：
```
feature/auth/ui/login/
├── LoginRoute.kt
├── LoginScreen.kt
├── LoginViewModel.kt      # StateFlow<LoginUiState> + onEvent(sealed UiEvent)
├── LoginContract.kt       # sealed UiEvent / UiState / Effect
└── component/
# 业务下沉 UseCase；副作用走 Effect；VM 保持薄
# 复杂度超阈值 → 就地升级为 Intent + reduce，不改模块
```

---

## 6. 风险与边界
- **双模维护成本**：通过"共享 PBF + 仅契约层不同"控制，避免两套分包体系。
- **自动检测误判**：以 `project-rules.md` 显式值为最终裁决，检测仅作首猜。
- **不要强制老 MVVM 项目重写**：MVVM 模式保持兼容，只施加 SRP 压力。

---

## 7. 落地状态（已采纳并落地）

上述 4 项确认均已拍板并执行：

1. **目标**：认可"模块化已达标，重点提升 MVI 为默认 + 极致单一职责"。
2. **自动检测默认值**：绿地 / 歧义项目默认采用 **MVI**，并在 `project-rules.md` 记录决定。
3. **落点范围**：参考与规则文件 + `.ai/skills/packs/android/*`（含 WorkBuddy 薄壳）全部落地。
4. **检测脚本**：已新增 `.ai/scripts/detect_arch.py`，输出 `detected:MVI|MVVM|ambiguous` + 信号命中清单，经 4 组 fixture 验证通过。

落地文件清单：`.ai/references/{architecture,package-structure,conventions}.md`、`.ai/project/rules/project-rules.md`、`.ai/project/prompts/project.prompt.md`、`.ai/skills/packs/android/{android-architecture,android-feature-dev,android-ui-platform}/SKILL.md` 及其 WorkBuddy 薄壳、`.ai/scripts/detect_arch.py`。

后续会话的读取链路：`project-rules.md` 的 `Architecture style = detected:...` 优先；未落档则跑 `detect_arch.py` 落档后再生成代码，已落档范式不被静默切换（切换需先确认）。
