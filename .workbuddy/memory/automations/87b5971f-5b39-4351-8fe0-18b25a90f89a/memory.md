# 自动化执行记录：刷新模型能力外部先验目录

任务：运行 `.ai/scripts/model_sync.py`，刷新 `.ai/model-catalog.yml`，并输出源状态 / 未匹配 / 未映射 / 新鲜度 / 人工关注五项报告。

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
