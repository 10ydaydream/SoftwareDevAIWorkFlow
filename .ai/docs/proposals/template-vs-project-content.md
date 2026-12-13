# ADR：项目特有内容用 `.ai/project/` 硬隔离（取代清单软隔离）

> 状态：已落地。背景：AIWorkflow 从模板仓库复制到真实项目后，模板升级与项目事实回写会同时修改 `.ai/`；升级的执行者可能是 AI agent，不一定会读归属清单。

## 0. 一句话结论

按**路径**硬隔离：`.ai/project/` 存放全部项目特有内容（镜像 `.ai/` 原目录结构），其余 `.ai/` 内容为模板区。升级时整块替换模板区、`project/` 一个字节不碰，由 `.ai/scripts/upgrade.py` 保证。**路径即规则，不依赖执行者读清单。**

## 1. 决策推导（第一性原理）

升级的本质是批量文件替换。要让它安全，核心问题是："靠什么判断哪些文件该被覆盖？"

| 判断依据 | 机制 | 风险 |
| --- | --- | --- |
| 内容判断 | 归属清单 / 语义标注 | 每次升级都要读清单、做判断；AI agent 可能直接 `cp -a` 覆盖 |
| 路径判断 | 目录边界 | 任何复制操作天然尊重边界；连最笨的 `cp` 也安全 |

**清单是软隔离——工具不读就白搭；目录是硬隔离——执行者是谁都安全。** 本仓库升级场景的执行者包含 AI agent，因此选硬隔离。

## 2. 目录结构（镜像式）

```text
.ai/
├── project/                      # ★ 硬隔离：升级永不触碰
│   ├── project-profile.yml       # 项目画像（stacks / tools）
│   ├── model-profile.yml         # 执行者能力档案（每项目实测）
│   ├── model-benchmarks.local.yml
│   ├── rules/project-rules.md    # 项目规则与事实
│   ├── prompts/project.prompt.md # 项目 Overlay
│   ├── references/               # 9 个事实文件（api-contracts / architecture / ...）
│   └── specs/<feature>/          # 运行时产物
├── rules/common-rules.md         # 以下全部 template-owned，升级可覆盖
├── references/                   # 跨项目稳定的内核规范（12 个）
├── skills/kernel/ + packs/<stack>/
├── scripts/  checklists/  prompts/common.prompt.md
├── openspec/template/  docs/  bridges/
└── model-sources.yml  model-catalog.yml   # 榜单先验，随模板更新
```

选镜像结构而非平铺：路径替换机械可验证（`references/x.md` → `project/references/x.md`），文件同目录互引保持不变，新增项目内容落点明确。

## 3. 升级机制

```bash
# 在目标项目根执行
python .ai/scripts/upgrade.py /path/to/AIWorkflow          # 真实升级
python .ai/scripts/upgrade.py /path/to/AIWorkflow --dry-run # 只看会改什么
```

脚本行为：
1. 对 `project/` 做 hash 快照；
2. 老项目若 profile 仍在旧位置（`.ai/project-profile.yml` 等），先迁入 `project/`（可 `--no-migrate-legacy` 关闭）；
3. 把 `project/` 挪到临时目录 → 整块替换 `.ai/` → 挪回；
4. 校验 `project/` hash 未变，变了就报错退出；
5. 提示重跑 `gen_bridges.py`。

脚本本身是 stdlib-only，随模板区升级。

## 4. 兼容层

升级后老项目可能还没迁走画像，因此：

- `gen_bridges.py`：`PROFILE_FILE = .ai/project/project-profile.yml`，不存在时 fallback `.ai/project-profile.yml`；
- `model_sync.py`：同样对新旧 `model-profile.yml` 做双路径读取。

这保证"先升级模板、后迁移项目文件"的顺序也安全。

## 5. 后果

**正面**：升级变成一条命令、零判断、零认知负担；执行者是 AI agent 也安全；项目事实不会再被 `cp -a` 冲掉。

**代价**：一次性迁移 14 个文件 + 约 100 处路径引用（已用脚本批量替换并验证）；`content-ownership.yml` 退场，归属由目录表达；模板默认的项目事实（如 `architecture.md`）若需更新，得手工同步到各项目——但这类文件本就是"项目事实"，不应被模板自动覆盖。

## 6. 未采纳方案

| 方案 | 否决理由 |
| --- | --- |
| 归属清单软隔离（上一版） | 依赖执行者读清单；AI agent 直接 `cp -a` 就失效 |
| 无隔离 | 项目事实会被覆盖 |
| 平铺式 project/ | 15 个异质文件混一层，新增内容无明确落点 |
| 把项目内容移出 `.ai/` | 破坏"`.ai/` 唯一复制单元"的架构约束 |
| 一次性改模板默认事实并推给所有项目 | 违反项目事实每项目一份的原则 |

## 相关文件

- `.ai/scripts/upgrade.py` — 升级器
- `.ai/references/enforcement-layer.md` — 哪些检查项进项目侧
- `.ai/references/packs.md` — 内核 / 能力包边界
- `.ai/docs/proposals/consolidate-into-ai-directory.md` — `.ai/` 单一复制单元的由来
