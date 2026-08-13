---
name: android-performance
description: Use to measure, budget, and gate Android performance and stability using 2026 mainstream tooling (Android Profiler, Perfetto, Jetpack Benchmark/Macrobenchmark, Baseline Profile, LeakCanary, Firebase Performance Monitoring / Android Vitals), and to enforce a Performance gate.
role: performance
---

# Android Performance & SRE / 性能与稳定性（2026 主流）

Use this skill for startup/jank/memory/battery/network regressions, before/after a change, or as the **Performance/SRE** role gate in orchestration. It establishes a performance budget and, when acting as the Performance role, returns a `role_signoff` (gate: performance).

Always follow `AGENTS.md` first.
始终优先遵循 `AGENTS.md`。

## Why / 为什么

2026 年 Android 性能工程的主流范式是 **预算驱动 + 自动化基准 + 设备/云实测 + 回归门禁**：用 Jetpack Benchmark/Macrobenchmark 把启动、滚动帧率、内存编入 CI 基线；用 Baseline Profile 改善启动与 jank；用 Perfetto/Android Profiler 定位瓶颈；用 Firebase Performance Monitoring / Android Vitals 看真实用户指标；超过预算即阻断合并。

## When to use / 何时用

- 关键路径、启动、大列表/媒体、动画/滚动、后台任务、网络层改动。
- 发布前性能门禁（Phase 5 或按需）。
- 编排模式下，作为 **Performance/SRE** 角色的子任务独立签收（返回 `role_signoff`）。

## Workflow / 工作流

1. **Budget first.** 与产品/架构确认预算（冷启动 < X ms、滚动 ≥ 60fps、内存峰值 < Y MB、APK/方法数限制等），写入/更新 `specs/<feature>/` 或参考文档。
2. **Measure.** 在真机/模拟器（优先真机）用 Android Profiler / Perfetto 采集：CPU、内存、电量、网络；frame timing 看 jank/掉帧。
3. **Benchmark.** 用 Jetpack Microbenchmark（小函数/UI 片段）与 Macrobenchmark（启动、滚动、动画）建立基线；生成并集成 Baseline Profile（R8 + Dex 布局 + 预编译）。
4. **Leak & stability.** 用 LeakCanary / StrictMode 查内存泄漏与主线程违规；检查 ANR（主线程阻塞、锁竞争、过大初始化）。
5. **Real-device / cloud.** 关键指标用 Firebase Test Lab / 设备云做广覆盖；对比 Android Vitals / Firebase Performance Monitoring 的字段数据。
6. **Compare & gate.** 前后对比，超出预算 → `passed: false` 列出超标项，回流 spec/design，而非盲目合并。

## Output / 输出

```yaml
role: performance
gate: performance
passed: true | false
metrics:
  cold_start_ms: 420
  scroll_fps: 58
  memory_peak_mb: 180
blockers:
  - "滚动帧率 58fps 低于预算 60fps（Macrobenchmark 实测）"
baseline_updated: specs/<feature>/performance-budget.md
```

## References / 参考

- `AGENTS.md` Performance 章节（避免重组/过度绘制/深层嵌套/启动耗时）。
- Jetpack Benchmark、Baseline Profile、Perfetto、Android Vitals、Firebase Performance Monitoring。
- `.ai/references/module-map.md`、`.ai/references/conventions.md` 中的性能相关约定。
