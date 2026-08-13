---
name: android-e2e-acceptance
description: Use to verify a feature or epic end-to-end against its acceptance criteria using 2026 mainstream testing: layered strategy (unit/integration/functional/E2E/real-device-cloud/visual/performance), AI-generated tests from spec/PRD/screenshots, and agentic QA loops via Maestro MCP / Appium MCP on emulators and device clouds.
role: test
---

# Android E2E & Acceptance Testing / 端到端与验收测试（2026 主流）

Use this skill as the verification gate for user-facing or cross-module Android changes: it confirms behavior against the spec's acceptance criteria, not just that the code compiles. It applies a **layered test strategy** and, where available, **agentic QA** where the agent writes a test, runs it on a live device/emulator, checks its own work, and saves a permanent test.

Always follow `AGENTS.md` first.
始终优先遵循 `AGENTS.md`。

## Layered test strategy / 分层测试策略（2026 主流）

不要靠单一工具覆盖全部。按层选工具，层层叠加：

| 层 | 工具（2026 主流） | 用途 |
|---|---|---|
| 单元（JVM 快反馈） | Robolectric、JUnit、Turbine（Flow） | ViewModel/UseCase/mapper 逻辑，秒级 |
| 集成 | Repository + fake DataSource、Hilt test | 数据层契约、错误映射 |
| 功能 / E2E | Espresso（原生 Android）、Maestro（YAML，跨 Android/iOS/Web） | 关键用户旅程 |
| 真机 / OEM 碎片化 | Firebase Test Lab（Robo 脚本式探索）、BrowserStack / Sauce Labs / Perfecto 设备云 | 三星/小米/Pixel 等 OEM 与 OS 版本矩阵 |
| 视觉回归 | Maestro visual（v2.2+ 自动检测布局/颜色/缺失元素差异）、截图 diff | UI 视觉一致性 |
| 性能 | Android Profiler（CPU/内存/网络/电量） | 启动、卡顿、内存泄漏、电量 |

## Agentic QA loop / Agentic 测试闭环（2026 主流）

1. 从 spec/PRD/截图/Figma 生成测试用例（BrowserStack Test Case Generator、MaestroGPT、KaneAI 等可把 PRD/截图/Figma 转成用例）。
2. Agent 写测试（Maestro YAML 或 Espresso），通过 **Maestro MCP / Appium MCP** 直接在 Android 模拟器/仿真器上 launch、tap、scroll、inspect、validate。
3. Agent 自查结果；选择器错了就自纠并重跑；通过后在 CI 中保存为**永久测试**。
4. 发布候选前用 Firebase Test Lab **Robo**（脚本式 AI 探索）做广覆盖冒烟。

> 人拥有"什么值得测"的判断与覆盖问责；AI 加速生成与执行，不替代 QA 决策。

## Workflow / 工作流

1. 读取 `specs/<feature>/requirements.md`（或任务验收标准）与 `tasks.md`。
2. 映射：每条 acceptance criterion（EARS/Given-When-Then）→ 至少一个测试用例；缺口标红。
3. 选层：核心旅程用 Espresso/Maestro；OEM 碎片化用设备云；视觉用 Maestro visual；性能用 Profiler。
4. 优先复用项目既有 fakes/fixtures/rules/断言风格（见 `android-test-gen`）。
5. 真机/模拟器验证导航、权限、相机、位置、通知、后台、媒体等平台能力。
6. 跑验证命令并报告准确命令与结果；无法跑的说明原因与剩余风险。
7. 输出 coverage-vs-criteria 报告（哪些验收标准已被测试覆盖，哪些未覆盖）。

## Tool selection guidance / 选型

- 纯 Android 原生、追求性能稳定 → Espresso 为主。
- 跨 Android/iOS/Web 一套语法、低门槛 → Maestro（YAML，MaestroGPT 自然语言生成）。
- 跨平台 WebDriver 生态（QA 已用） → Appium。
- 立即要真实设备覆盖、不愿写脚本 → Firebase Test Lab Robo。
- OEM 碎片化矩阵 → BrowserStack / Sauce Labs / Perfecto 设备云。
- 性能/内存/电量 → Android Profiler。

## Constraints / 硬约束

- 不接真实网络/登录态/外部服务到测试（用 fake/in-memory）；控制时间/dispatcher/随机性。
- 不写真实设备专属假设；避免 flaky（Maestro 内置智能等待优于硬 sleep）。
- 涉及混淆发布的改动，必须在 `minifyEnabled true` 的 release 构建验证关键路径（见 `android-quality-release` 与 `obfuscation.md`）。
- 安全/支付/加密相关路径必须由人类复核测试覆盖与预期。

## Related skills / 相关技能

- `android-test-gen` — 单元/VM/Repo/Compose 测试生成细节。
- `android-quality-release` — lint、assemble、release 构建、CI 验证。
- `android-requirements` — acceptance criteria 的来源。
- `android-orchestrator` — 本技能作为 Phase 4 验证门禁被调用。

## Output / 输出

```md
Feature / epic: {name}
Acceptance criteria coverage:
- {criterion} | test={path/flow} | status={covered|gap}
Layers executed:
- unit: {cmd + result}
- e2e (Maestro/Espresso): {flow + result}
- real-device cloud: {matrix + result}   # 如适用
- visual: {diff result}                  # 如适用
- performance: {Profiler findings}       # 如适用
Gaps / not covered: {list}
Residual risks: {list}
```
