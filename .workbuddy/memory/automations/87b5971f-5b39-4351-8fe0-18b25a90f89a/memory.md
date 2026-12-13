# 自动化执行记录：刷新模型能力外部先验目录

任务：运行 `.ai/scripts/model_sync.py`，刷新 `.ai/model-catalog.yml`，并输出源状态 / 未匹配 / 未映射 / 新鲜度 / 人工关注五项报告。

## 2026-12-01 09:12
- 3/3 源 ok（llmstats 313 与 07:04 同、aider 68 content_as_of 2025-10-03=424 天、manual 0）；数据无变化，catalog 除 generated_at 外内容一致（+42/-42）。
- 同日二次运行（07:04 → 09:12 仅隔 2 小时），属重复调度；上轮写入仍未提交，git HEAD 基线仍 11-16 → 仓库快照 15.0 天，已越 stale_after_days=14（连续第二次周更未落库）。
- watchlist 8/8 命中 23 条，unmatched_patterns 空；截断无改善：85 命中/62 多轴/仅留 23，丢 39 条多轴；gpt-5 19 命中 12 多轴、3 名额仍被 Aider-only high/medium/low 占满。
- 盲区 98 拆分完成：35 条「被模式覆盖但被截断」（Claude Opus 4.8 8 指标、Claude Sonnet 5 7 指标等），63 条「真命名未覆盖」——新发现 Claude Mythos / Claude Fable 家族名不在 claude-opus|sonnet 前缀覆盖内，另有 MiniMax M2.7/M3、Hy3/Hy4、Inkling 2、Beam 1.0、LongCat-2.5、Seed 2.1。
- 未映射 53 项（catalog 只落 top22）；较 11-16 增长 ≥3 的仅 terminal-bench-science-0.1 13→17、sec-bench-pro 8→11（后者属故意排除）；新出现 frontiercode-2.0(7)、frontierswe-v2(7) 版本分裂。
- axis_map 17 键全部有数据，无失效键。
- 相对 HEAD 唯一轴档变化仍是 Claude Opus 4.7 tool_loop high→medium（上轮已记录），本轮无新增翻转。
- model-profile 仍 model: TBD、last_verified 2026-09-28（64 天），先验对 trust 无效。
- 未改配置，未执行 git 操作。

## 2026-12-01 07:04
- 3/3 源 ok（llmstats 306→313、aider 68 content_as_of 仍 2025-10-03=424 天、manual 0）；仅 catalog 被改（+42/-42），generated_at 2026-11-16T09:11→2026-12-01T07:04。
- 但 git HEAD 基线仍是 11-16，说明 11-23 那次的写入又没留存 —— 连续第二次"未提交周更被覆盖"，仓库快照实际间隔 14.9 天（>refresh 7、逼近 stale 14）。
- watchlist 8/8 命中 23 条，unmatched_patterns 空；目录构成无增减。
- 排序缺陷升级为可判定结论：scored[:3] 按"映射指标平均百分位"排序 = 指标越多越吃亏。Claude Opus 4.8（8 指标/3 轴）、Claude Sonnet 5（7/3）被排除，gpt-5 的 12 条多轴候选全丢、3 名额被 Aider-only 的 high/medium/low 占满。全 8 模式 85 命中/62 多轴，仅留 15 条多轴，47 条被丢。
- 命名盲区 61→98（≥3 映射指标未入目录）；轴覆盖：tool_loop 17、long_context 13、stack_correctness 12。
- 轴档翻转延续：Claude Opus 4.7 tool_loop high→medium（mcp-atlas 0.6744→0.6591，均值 0.7462 破 0.75），属边界敏感。
- 未映射 top8 与上轮完全一致、无增长；frontierswe/frontiercode-1.1 连续 5 轮建议未裁决；deepswe(14) 与已映射 deepswe-1.1 同族分裂。
- model-profile 仍 model: TBD、last_verified 2026-09-28（64 天），本轮先验对 trust 无效。
- 未改配置，未执行 git 操作。

## 2026-11-23 09:17
- 3/3 源 ok（llmstats 306→313、aider 68 content_as_of 仍 2025-10-03=416 天、manual 0）；catalog generated_at 2026-11-16T09:11→2026-11-23T09:17，正好 7 天，唯一被改文件（+42/-42）。
- watchlist 8/8 命中 23 条，unmatched_patterns 为空；榜单总模型 377，有映射指标的 278。
- 截断偏差略缓但仍在：85 命中 / 60 多轴 / 仅留 23，37 条多轴被丢；gpt-5 仍 19 命中 11 多轴、3 名额被 Aider-only 的 high/medium/low 变体占满（GPT-5.1 Codex 3 轴被丢）。
- 命名盲区显著扩大：≥3 映射指标的未覆盖模型 61→98（Claude Opus 4.8 8 指标 3 轴、Claude Sonnet 5 7/3、Claude Fable/Mythos、MiniMax M2.7/M3、Hy3/Hy4、Beam、Inkling 均无覆盖）。
- 首次出现轴档翻转：Claude Opus 4.7 tool_loop high→medium，因 mcp-atlas 百分位 0.6744→0.6591 使两指标均值 0.7538→0.7462 跌破 0.75 阈值，属边界敏感。
- 未映射：livecodebench 77（故意）、aider-polyglot-1try 68、humaneval 65、scicode 37、frontiercode-1.1 25、program-bench 20、terminal-bench-science-0.1 17、frontierswe 16；新发现 deepswe(14) 与已映射的 deepswe-1.1 同族分裂。
- model-profile.yml 仍 model: TBD、last_verified 2026-09-28（56 天），先验无法落到 agent。
- 未改任何配置，未执行 git 操作。

## 2026-11-02 09:17
- 3/3 源 ok（llmstats 288→297、aider 68 content_as_of 仍 2025-10-03、manual 0）；catalog generated_at 更新，间隔 7 天符合周期，唯一被改文件。
- watchlist 8/8 命中，23 条（+1：Kimi K3.1 Pro），unmatched_patterns 为空。
- 关键新发现：脚本 `scored[:3]` 按「映射指标平均百分位」截断，导致单指标打满的 Aider 陈旧条目挤掉多轴新模型。gpt-5 模式 19 候选只留 3 条全来自 Aider（其余 GPT-5.5/5.6 Sol/5.1 Codex 等 11 条 ≥2 轴候选被丢弃），gpt-5 因此只剩 stack_correctness 一条先验。全 8 模式 85 候选仅留 23，45 条 ≥2 轴候选被截断。
- watchlist 存在命名盲区：Claude Mythos / Claude Fable / GPT-6 / MiniMax M 等 57 个 ≥3 映射指标模型无覆盖。
- 指标 ID 裂变：swe-lancer 与 swe-lancer-(ic-diamond-subset)、terminal-bench-4.0 与 -aa、frontiercode-1.1 与 -extended 被拆成多条分布。
- Aider 陈旧 388→395 天；上轮建议（frontierswe / frontiercode-1.1 入 axis_map）仍未采纳。
- 未改任何配置文件，未执行 git 操作。

## 2026-10-26 09:06
- 3/3 源全部 ok（llmstats 288 模型、aider 68 模型 content_as_of=2025-10-03、manual 0 模型）。
- catalog generated_at 由 2026-09-28T22:26 → 2026-10-26T09:06，唯一被修改的文件。
- watchlist 8/8 命中，unmatched_patterns 为空；22 条模型入目录。
- 关键发现：Aider 榜停在 2025-10-03（388 天），5/22 目录条目仅来自该源，`gpt-5` 模式全部命中都只来自它。
- 上两次刷新间隔 28 天，超过 stale_after_days=14，中间约漏 3 次周更。
- 未映射指标增长最快的：scicode 24→31、program-bench 11→16、frontiercode-1.1 20→23；新增 posttrainbench/pinchbench/swe-marathon。
- 结论与建议：建议评估新增 `frontierswe` → long_context_topology、`frontiercode-1.1` → stack_correctness；livecodebench 保持不映射。均需人工决策，未改 model-sources.yml。

## 2026-11-16 09:11
- 3/3 源 ok（llmstats 297→306、aider 68 content_as_of 仍 2025-10-03=409 天、manual 0）；catalog generated_at 更新，唯一被改文件。
- 发现上轮（11-09）对 catalog 的写入未留存：git HEAD 仍是 2026-11-02T09:17 版本，本次属"提交基线后 14 天"，正好卡在 stale_after_days 阈值上。
- watchlist 8/8 命中 23 条，unmatched_patterns 为空；≥3 映射指标的未覆盖模型 59→61。
- 截断偏差无变化：gpt-5 19 命中/12 多轴，3 名额仍被 Aider-only 三个 effort 变体占满，只剩 stack_correctness；全 8 模式 85 命中、62 多轴候选仅留 23，47 条多轴候选被丢弃。
- 一致性问题：watchlist 的连字符模式（claude-opus / gpt-5）同时命中连字与空格两套命名族，导致命名变体挤占名额。
- 未映射指标增长平缓（program-bench 17→18、swe-atlas 8→9）；frontierswe 16 / frontiercode-1.1 25 连续四轮未决策。
- 未改任何配置，未执行 git 操作。

## 2026-11-09 21:32
- 3/3 源 ok（llmstats 297→299、aider 68 content_as_of 仍 2025-10-03=402 天、manual 0）；catalog generated_at 更新，正好间隔 7 天未 stale，唯一被改文件。
- watchlist 8/8 命中 23 条，unmatched_patterns 为空；但 ≥3 轴未覆盖模型 57→59。
- 截断偏差恶化：gpt-5 19 命中/12 条多轴，3 名额全被 Aider-only 变体占满，仍只剩 stack_correctness 一轴；全 8 模式 62 多轴候选仅留 15，47 条被丢。
- 未映射增长平缓（scicode+1=37、claw-eval+2=16、program-bench+1=17、skillsbench+1=11，新增 swe-atlas-codebase-qna 8）；frontierswe/frontiercode-1.1 连续三轮未采纳。
- 新发现：model-profile.yml 的 model 仍 TBD、last_verified 已 42 天，catalog 先验无法落到 agent，等于本轮刷新对 trust 无效。
- 未改任何配置，未执行 git 操作。
