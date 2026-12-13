# ADR：模板初始内容与项目特有内容的分区管理

> 状态：已决策（渐进迁移）。背景：AIWorkflow 从模板仓库复制到真实项目后，模板升级与项目事实回写会同时修改 `.ai/`，若无边界就会互相覆盖。

## 0. 一句话结论

按**内容归属**分区，而不是按文件类型分区：`.ai/` 内所有内容标注为 `template-owned`（模板初始，升级可覆盖）或 `project-owned`（项目特有，升级必须保留）；用清单文件 `.ai/content-ownership.yml` 作为唯一判据，**目标态**是把项目区物理收敛到 `.ai/project/`，当前采用清单标记 + 渐进迁移，不做一次性大搬迁。

## 1. 现状问题

当前 `.ai/references/` 是平铺目录，里面同时放着两类文件：

| 类 | 文件举例 | 复制后的行为 |
| --- | --- | --- |
| 模板初始（跨项目稳定） | `task-router.md`、`goal-brief.md`、`verification-standard.md`、`packs.md`、`orchestration-contract.md` | 每次模板升级应覆盖为新版 |
| 项目特有（每项目不同） | `api-contracts.md`、`architecture.md`、`module-map.md`、`key-classes.md`、`conventions.md`、`obfuscation.md`、`package-structure.md`、`android-kotlin-defaults.md` | 升级时**必须保留**项目已填内容 |

另有 `project-profile.yml`、`model-profile.yml`、`rules/project-rules.md`、`prompts/project.prompt.md`、`model-benchmarks.local.yml`、`specs/<feature>/` 也属于项目特有，但分散在不同目录，仅靠"按需加载"和 TBD 标记区分。

**风险**：模板升级用 `cp -a` 整目录覆盖时，项目事实被静默冲掉；反过来，项目特化改动合并回模板时会污染模板。

## 2. 为什么不做一次性物理迁移

统计过影响面：上述项目事实类文件共有 **107 处路径引用**，分布在根 `AGENTS.md`、README、教程、skills、rules、prompts 与根级桥接产物中。一次性挪进 `.ai/project/` 会同时改动上百处引用，而收益只是目录更整齐——与"一处维护、低漂移"的目标不符，且违反本仓库反对的大爆炸式重构。

因此采用**清单优先、渐进收敛**：先让归属变得机器可判，再按真实升级需求逐步迁移。

## 3. 决策

### 3.1 唯一判据

> **跨项目稳定、改了要推给所有项目 → `template-owned`；每项目不同、改了只影响本项目 → `project-owned`。**

同一文件里两种内容并存时（如 `project-rules.md` 的通用骨架 + 项目事实），`project-owned` 优先，并在升级时走"对比合并"而非覆盖——与教程第 1 步的既有约定一致。

### 3.2 清单 `.ai/content-ownership.yml`

```yaml
ownership_version: 1

template_owned:
  - AGENTS.generic-template.md
  - rules/common-rules.md
  - references/task-router.md
  - references/goal-brief.md
  - references/verification-standard.md
  - references/packs.md
  - references/orchestration-contract.md
  - references/enforcement-layer.md
  - references/tool-compatibility.md
  - skills/
  - scripts/
  - checklists/
  - prompts/common.prompt.md
  - openspec/template/
  - docs/
  - bridges/

project_owned:
  - project-profile.yml
  - model-profile.yml
  - rules/project-rules.md
  - prompts/project.prompt.md
  - references/api-contracts.md
  - references/architecture.md
  - references/module-map.md
  - references/key-classes.md
  - references/conventions.md
  - references/obfuscation.md
  - references/package-structure.md
  - references/android-kotlin-defaults.md
  - model-benchmarks.local.yml
  - specs/

# 目标态：新项目特有文件一律写入 .ai/project/，升级时整目录保留。
target_project_dir: .ai/project/
```

清单只支持最小 YAML 子集（顶层键 + 行内/逐行列表），与 `project-profile.yml` 的解析口径一致。

### 3.3 升级规则

1. 从模板升级时，只覆盖 `template_owned` 列出的路径；`project_owned` 路径**从不覆盖**。
2. 清单本身是 `template-owned`；若新增了项目特有文件，项目侧可在清单追加，但模板升级会提示冲突并要求人工确认。
3. 新增项目特有文件时**一律写入 `.ai/project/`**，不再往 `.ai/references/` 平铺目录里加。
4. `project_owned` 文件的变更必须纳入知识沉淀门禁（更新 `last_verified`），与教程第 17 节一致。
5. 模板仓库自身是模板示例：其中 `project_owned` 文件保留的是**默认值/TBD**，不代表任何真实项目事实。

### 3.4 迁移触发条件

满足任一条件时，把某个 `project_owned` 文件物理迁入 `.ai/project/` 并批量改引用：

- 该文件因模板升级被覆盖过一次（说明清单不足以保护）。
- 新增同类的第 3 个项目特有文件（Rule of Three）。
- 引用该文件的路径数降到 20 以下（迁移成本可接受）。

## 4. 后果

**正面**：归属机器可判、升级不冲掉项目事实、新增项目内容有明确落点、无需一次性重排上百处引用。

**代价**：多一份清单需要维护；平铺目录在过渡期仍混合两类内容，靠清单而非目录名区分——因此第 3.3 节第 3 条（新文件进 `.ai/project/`）必须严格执行，否则过渡期会无限延长。

## 5. 未采纳方案

| 方案 | 否决理由 |
| --- | --- |
| 按项目类型分叉多套模板 | 已被 `full-stack-composable-workflow.md` 否决，且会放大同一问题 N 倍 |
| 一次性把 8 个事实文件移入 `.ai/project/` | 107 处引用同时变化，风险大于收益 |
| 只靠文件名前缀（如 `project.*`）区分 | 无法覆盖已有文件，也无法表达"同一文件两类内容"的情况 |
| 不区分，靠 AI 读的时候自己判断 | 升级覆盖与事实漂移仍会发生，正是要解决的问题 |

## 相关文件

- `.ai/references/packs.md` — 内核 / 能力包边界
- `.ai/references/enforcement-layer.md` — 哪层进入项目侧执行
- `.ai/docs/proposals/consolidate-into-ai-directory.md` — `.ai/` 单一复制单元的由来
