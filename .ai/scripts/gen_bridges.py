#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Generate cross-tool bridge files so every AI coding tool can trigger the
AIWorkflow role-based skills (`.agent/skills/*`) by role.

Output:
  .cursor/rules/<skill>.mdc            (Cursor, auto-attach on Android files)
  .cursor/rules/android-role-routing.mdc (Cursor, always-on role model)
  .claude/commands/<skill>.md          (Claude Code slash commands)
  agents.toml                          (Codex Multi-Agent v2 role agents)
  .windsurfrules                       (Windsurf rules)
  .aider.conf.yml                      (Aider config)

Run:  python .ai/scripts/gen_bridges.py
Re-run any time after editing the skills to refresh the bridges.
"""

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent  # .../10_Projects/AIWorkflow

# skill dir name -> (role_key, role_name_zh, short_desc)
SKILLS = {
    "android-requirements":   ("product",      "产品 Product",        "需求→规格(EARS)→设计→追溯矩阵"),
    "android-architecture":   ("architecture", "架构 Tech Lead",      "设计、模块边界、技术选型、依赖方向"),
    "android-feature-dev":    ("dev",          "开发 Dev",            "按 spec 实现功能模块"),
    "android-ui-platform":    ("dev",          "开发 Dev",            "UI / 平台层实现"),
    "android-data-network":   ("dev",          "开发 Dev",            "数据层与网络层实现"),
    "android-refactor":       ("dev",          "开发 Dev",            "保持行为不变的安全重构"),
    "android-bugfix":         ("dev",          "开发 Dev",            "缺陷定位与修复"),
    "android-test-gen":       ("test",         "测试 Test",           "测试设计与单元/局部测试生成"),
    "android-e2e-acceptance": ("test",         "测试 Test",           "端到端/验收测试与 agentic QA 闭环"),
    "android-quality-release":("release",      "发布 DevOps",         "构建、CI/CD、发布、灰度、回滚"),
    "android-security":       ("security",     "安全与隐私 Security", "安全与隐私评审，高危一票否决"),
    "android-performance":    ("performance",  "性能 / SRE",          "性能预算、稳定性、资源占用评测"),
    "android-orchestrator":   ("orchestrator", "编排 Orchestrator",   "role-first 拆分+派发+汇总+门禁"),
}

ROLE_NAMES = {
    "product": "产品 Product", "architecture": "架构 Tech Lead", "dev": "开发 Dev",
    "test": "测试 Test", "release": "发布 DevOps", "security": "安全与隐私 Security",
    "performance": "性能 / SRE", "orchestrator": "编排 Orchestrator",
}

ROLE_SKILLS = {
    "product": "android-requirements",
    "architecture": "android-architecture",
    "dev": "android-feature-dev / android-ui-platform / android-data-network / android-refactor / android-bugfix",
    "test": "android-test-gen / android-e2e-acceptance",
    "release": "android-quality-release",
    "security": "android-security",
    "performance": "android-performance",
}

GLOBS = "**/*.kt,**/*.kts,**/*.java,**/*.xml,**/*.gradle,**/AndroidManifest.xml"

CREATED = []


def write(rel: str, text: str) -> None:
    p = ROOT / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")
    CREATED.append(str(p.relative_to(ROOT)))


def skill_mdc(skill: str, role: str, role_name: str, desc: str) -> str:
    return f"""---
description: {role_name} role — {desc} (role={role})
globs: {GLOBS}
alwaysApply: false
---

You are acting as the **{role_name}** role in the AIWorkflow 7-role model.

When acting in this role, READ the skill file `.agent/skills/{skill}/SKILL.md` first (do NOT inline it here — this keeps context small; load it only when the task needs this role), then execute its workflow for the current task and return the result using the deliverable schema in `.ai/references/orchestration-contract.md` (include `role_signoff` when your role is Test / Security / Performance).

If you hit an AGENTS.md stop condition (new public API, cross-feature dependency, `:core:*` sink, schema/route/DI change), escalate to the human — do not self-resolve.
"""


def routing_mdc() -> str:
    rows = "\n".join(f"| {ROLE_NAMES[r]} | {ROLE_SKILLS[r]} |" for r in
                     ["product", "architecture", "dev", "test", "release", "security", "performance"])
    return f"""---
description: AIWorkflow 七类资深角色模型与 role→skill 路由（始终加载）
globs: **/*
alwaysApply: true
---

# AIWorkflow 七类资深角色模型 / 7-Role Model

本仓库采用基于角色的协作：先给任务定 `role`，再去读对应的技能 `.agent/skills/<name>/SKILL.md`。

| 角色 Role | 默认技能 Skill |
|---|---|
{rows}

编排层：android-orchestrator（role-first 拆分+派发+汇总+门禁）。

协作链 / Role chain：产品 → 架构 → 开发 → 测试 →（发布 / 安全 / 性能 并行评审）。
测试独立签收（质量否决权）；安全高危、性能超预算为一票否决。命中 AGENTS.md stop condition 一律上报人类。
"""


def claude_command(skill: str, role: str, role_name: str, desc: str) -> str:
    return f"""---
description: {role_name} role — {desc} (reads .agent/skills/{skill}/SKILL.md)
---

You are acting as the **{role_name}** role in the AIWorkflow 7-role model.

1. Read and follow `.agent/skills/{skill}/SKILL.md` exactly.
2. Execute its workflow against the current task / selection.
3. Return the result using the deliverable schema in `.ai/references/orchestration-contract.md` (include `role_signoff` when your role is Test / Security / Performance).
4. If you hit an AGENTS.md stop condition, stop and ask the human — do not self-resolve.
"""


def codex_toml() -> str:
    agents = []
    for r in ["product", "architecture", "dev", "test", "release", "security", "performance", "orchestrator"]:
        if r == "orchestrator":
            skill = "android-orchestrator"
            skill_list = "android-orchestrator"
        else:
            skill = ROLE_SKILLS[r].split(" / ")[0]
            skill_list = ROLE_SKILLS[r]
        prompt = (
            f"你是{ROLE_NAMES[r]}角色。先读 .agent/skills/{skill}/SKILL.md 并严格按其流程执行"
            f"（该角色对应技能：{skill_list}）。产出遵循 .ai/references/orchestration-contract.md 的 deliverable 结构"
            f"（Test/Security/Performance 角色须返回 role_signoff 门禁结论）。命中 AGENTS.md stop condition 必须上报人类，不得自行决定。"
        )
        agents.append(f"""[agents.{r}]
name = "{r}"
description = "{ROLE_NAMES[r]} 角色技能：{skill_list}"
prompt = \"\"\"{prompt}\"\"\"
""")
    header = """# Codex Multi-Agent v2 — AIWorkflow 7-role agents (skeleton)
# 把本文件放在仓库根（agents.toml）或并入你的 codex 配置。
# 每个角色 agent 会读取对应的 .agent/skills/<name>/SKILL.md。
# 注意：codex 各版本 TOML 字段名可能不同，请以官方文档为准；此处为可启动骨架。

"""
    return header + "\n".join(agents)


def windsurf_rules() -> str:
    rows = "\n".join(f"- **{ROLE_NAMES[r]}** → `@.agent/skills/{ROLE_SKILLS[r].split(' / ')[0]}/SKILL.md`" for r in
                     ["product", "architecture", "dev", "test", "release", "security", "performance"])
    return f"""# Windsurf Rules — AIWorkflow 7-Role Model

本仓库采用基于角色的协作。给任务定 `role` 后，读取对应技能并按其流程执行。

## 角色 → 技能映射
{rows}
- **编排 Orchestrator** → `@.agent/skills/android-orchestrator/SKILL.md`

## 规则
- 协作链：产品 → 架构 → 开发 → 测试 →（发布 / 安全 / 性能 并行）。
- 测试独立签收（质量否决权）；安全高危、性能超预算一票否决。
- 命中 AGENTS.md stop condition（新 public API、跨 feature 依赖、`:core:*` 下沉、schema/route/DI 变更）一律上报人类。
- 子任务产出遵循 `.ai/references/orchestration-contract.md` 的 deliverable 结构（Test/Security/Performance 含 `role_signoff`）。
"""


def aider_conf() -> str:
    return """# Aider config — AIWorkflow 7-Role Model
# 让 aider 始终读取规则与技能入口；角色技能在对话里用 @ 引用。

read:
  - AGENTS.md
  - .ai/rules/common-rules.md
  - .ai/rules/project-rules.md

# 触发某角色时，在对话中 @ 对应技能，例如：
#   @.agent/skills/android-security/SKILL.md 评审本次改动的 security 门禁
# 角色 → 技能：
#   产品 product        -> .agent/skills/android-requirements/SKILL.md
#   架构 architecture   -> .agent/skills/android-architecture/SKILL.md
#   开发 dev            -> android-feature-dev / android-ui-platform / android-data-network / android-refactor / android-bugfix
#   测试 test           -> android-test-gen / android-e2e-acceptance
#   发布 release        -> .agent/skills/android-quality-release/SKILL.md
#   安全 security       -> .agent/skills/android-security/SKILL.md
#   性能 performance    -> .agent/skills/android-performance/SKILL.md
#   编排 orchestrator   -> .agent/skills/android-orchestrator/SKILL.md
"""


def main() -> None:
    # Cursor
    write(".cursor/rules/android-role-routing.mdc", routing_mdc())
    for skill, (role, role_name, desc) in SKILLS.items():
        write(f".cursor/rules/{skill}.mdc", skill_mdc(skill, role, role_name, desc))

    # Claude Code
    for skill, (role, role_name, desc) in SKILLS.items():
        write(f".claude/commands/{skill}.md", claude_command(skill, role, role_name, desc))

    # Codex
    write("agents.toml", codex_toml())

    # Windsurf
    write(".windsurfrules", windsurf_rules())

    # Aider
    write(".aider.conf.yml", aider_conf())

    print(f"Generated {len(CREATED)} bridge files:")
    for c in CREATED:
        print("  ", c)


if __name__ == "__main__":
    main()
