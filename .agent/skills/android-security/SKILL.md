---
name: android-security
description: Use to review Android code, configuration, and dependencies for security and privacy risks using 2026 mainstream practices (OWASP MASVS/MASTG, secret scanning, dependency CVE scanning, network/permission/privacy review), and to gate releases on a Security gate.
role: security
---

# Android Security & Privacy / 安全与隐私评审（2026 主流）

Use this skill whenever a change touches secrets, authentication, networking, storage, permissions, third-party SDKs, build/release config, or any code that handles user data. It produces a security review conclusion and, when acting as the **Security** role in orchestration, a `role_signoff` (gate: security).

Always follow `AGENTS.md` first.
始终优先遵循 `AGENTS.md`。

## Why / 为什么

2026 年移动安全的主流做法是 **shift-left + 自动化 + 门禁**：把安全评审嵌入 PR/CI，用工具做秘密扫描、依赖 CVE 扫描与静态分析，用 OWASP MASVS 做控制项对照，而非上线前一次性人工审计。Android 侧关键关注：密钥/令牌泄露、过度权限、明文/弱传输、不安全存储、WebView/深链暴露、混淆遗漏、隐私合规（数据最小化、Play 数据安全）。

## When to use / 何时用

- 命中 `AGENTS.md` stop condition 中与安全相关的项（签名密钥、secrets、权限模型变更）。
- 新增/修改 网络层、登录鉴权、支付、本地存储、WebView、Deep Link、SDK 集成。
- 发布前安全门禁（Phase 5 或按需）。
- 编排模式下，作为 **Security** 角色的子任务独立签收（返回 `role_signoff`）。

## Workflow / 工作流

1. **Scope.** 读 `AGENTS.md`、`.ai/references/obfuscation.md`、本次 diff/模块。明确检查范围（代码 / 配置 / 依赖 / 隐私）。
2. **Secret & credential scan.** 运行 gitleaks / trufflehog / detect-secrets（或项目等价工具）于改动与历史；报告命中，禁止把密钥/令牌写入源码、资源、截图、测试夹具。
3. **Dependency CVE scan.** 用 OWASP Dependency-Check / Snyk / OSV-Scanner / Dependabot 检查传递依赖，列出高危与修复建议。
4. **Static & config review.** 对照 OWASP MASVS 关键控制项：
   - 权限最小化：检查 Manifest 权限与运行时权限调用是否合理、是否可降级。
   - 网络安全：`network security config`、证书固定、TLS 版本、明文流量禁用。
   - 存储：Keystore / `EncryptedSharedPreferences` / `EncryptedFile`，避免外部存储明文、`SharedPreferences` 存敏感数据。
   - WebView / Deep Link：URL 校验、JS 注入、意图过滤暴露面。
   - 混淆：反射/序列化/Manifest/DI/JNI/WebView 相关类是否 `@Keep`，必要时脱敏。
5. **Privacy review.** 数据最小化、日志脱敏、Play 数据安全表单一致性、PIPL/GDPR 要点（如涉及）。
6. **Gate decision.** 给出 must-fix 项与 nice-to-have；高危未修复 → 门禁不通过（`passed: false`，列出 blockers）。

## Output / 输出

返回结构（编排模式写入 deliverable 的 `role_signoff`）：

```yaml
role: security
gate: security
passed: true | false
blockers:
  - "硬编码 API key 于 BuildConfig（gitleaks 命中）"
recommendations:
  - "改用 Android Keystore + 后端下发"
  - "networkSecurityConfig 禁用 cleartextTraffic"
```

## References / 参考

- `AGENTS.md` Security and Privacy 章节、Hard Constraints（禁止泄露密钥/隐私数据）。
- `.ai/references/obfuscation.md` — 混淆与 `@Keep` 规范。
- OWASP MASVS / MASTG、OWASP Mobile Top 10、Play 数据安全（Data safety）。
