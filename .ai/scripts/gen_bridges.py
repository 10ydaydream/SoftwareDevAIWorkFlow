#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Generate cross-tool bridge files so every AI coding tool can trigger the
AIWorkflow role-based skills (`.agent/skills/*` for Android, `.agent/skills-generic/*`
for any project) by role.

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

# Generic (project-agnostic) skills: name -> (role_key, role_name_zh, short_desc)
# 这些技能与语言/框架无关，适用于后端/前端/iOS/数据/基础设施等任意项目。
GENERIC_SKILLS = {
    "requirement-analysis": ("product",     "产品 Product",        "把模糊需求转成可测工程需求"),
    "openspec":             ("product",     "产品 Product",        "生成 feature 规格(proposal/design/specs/tasks)"),
    "task-breakdown":       ("architecture","架构 Tech Lead",      "feature 拆为小任务+依赖+验收+测试"),
    "implementation":       ("dev",         "开发 Dev",            "按规格实现已批准任务"),
    "testing":              ("test",        "测试 Test",           "单元/集成/回归验证"),
    "review":               ("test",        "测试 Test",           "架构/质量/安全/性能工程评审"),
    "debug":                ("dev",         "开发 Dev",            "根因分析:复现→分析→修复→回归"),
    "release":              ("release",     "发布 DevOps",         "生成 changelog/release notes/版本摘要"),
    "learning":             ("knowledge",   "知识 Knowledge",      "沉淀决策/方案/经验为可复用知识"),
}

GENERIC_DIR = ".agent/skills-generic"

ROLE_NAMES = {
    "product": "产品 Product", "architecture": "架构 Tech Lead", "dev": "开发 Dev",
    "test": "测试 Test", "release": "发布 DevOps", "security": "安全与隐私 Security",
    "performance": "性能 / SRE", "orchestrator": "编排 Orchestrator", "knowledge": "知识 Knowledge",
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
description: {role_name} 角色 — {desc}（role={role}）
globs: {GLOBS}
alwaysApply: true
---

你正在以 AIWorkflow 七角色模型中的 **{role_name}** 角色行动。

扮演此角色时，先读取技能文件 `.agent/skills/{skill}/SKILL.md`（不要在此内联，保持上下文精简；仅当任务需要该角色时才加载），再按其流程执行当前任务，并依据 `.ai/references/orchestration-contract.md` 的 deliverable 结构返回结果（当你的角色是 Test / Security / Performance 时，须含 `role_signoff` 门禁结论）。

若命中 AGENTS.md 的 stop condition（新 public API、跨 feature 依赖、`:core:*` 下沉、schema/route/DI 变更），上报人类，不要自行解决。
"""


def generic_skill_mdc(skill: str, role: str, role_name: str, desc: str) -> str:
    return f"""---
description: {role_name} 角色 — {desc}（通用技能，role={role}）
globs: **/*
alwaysApply: false
---

你正在以 **{role_name}** 角色行动（通用技能，跨项目可用，与语言/框架无关）。

扮演此角色时，先读取技能文件 `.agent/skills-generic/{skill}/SKILL.md`（不要在此内联，保持上下文精简），再按其工作流执行；若项目有 `AGENTS.md` / `.ai/rules/` / `.ai/references/`，先读取这些项目上下文再开始。

若项目定义了 stop condition（新 public API、跨模块依赖、破坏性 schema/接口变更等），命中时上报人类，不要自行解决。
"""


def routing_mdc() -> str:
    rows = "\n".join(f"| {ROLE_NAMES[r]} | {ROLE_SKILLS[r]} |" for r in
                     ["product", "architecture", "dev", "test", "release", "security", "performance"])
    generic_rows = "\n".join(f"| {GENERIC_SKILLS[s][1]} | `.agent/skills-generic/{s}/SKILL.md` |" for s in GENERIC_SKILLS)
    return f"""---
description: AIWorkflow 七类资深角色模型与 role→skill 路由（始终加载）
globs: **/*
alwaysApply: true
---

# AIWorkflow 七类资深角色模型

本仓库采用基于角色的协作：先给任务定 `role`，再去读对应的技能 `.agent/skills/<name>/SKILL.md`。

| 角色 | 默认技能 |
|---|---|
{rows}

编排层：android-orchestrator（role-first 拆分+派发+汇总+门禁）。

协作链：产品 → 架构 → 开发 → 测试 →（发布 / 安全 / 性能 并行评审）。
测试独立签收（质量否决权）；安全高危、性能超预算为一票否决。命中 AGENTS.md stop condition 一律上报人类。

## 通用技能 / Generic Track（跨项目，与语言/框架无关）

下列技能位于 `.agent/skills-generic/`，适用于任意项目（后端/前端/iOS/数据/基础设施），流程与 Android 无关：

| 角色 | 通用技能 |
|---|---|
{generic_rows}

通用技能链：`requirement-analysis` → `openspec` → `task-breakdown` → `implementation` → `testing` → `review` → `release` → `learning`。
"""


def claude_command(skill: str, role: str, role_name: str, desc: str) -> str:
    return f"""---
description: {role_name} 角色 — {desc}（读取 .agent/skills/{skill}/SKILL.md）
---

你正在以 AIWorkflow 七角色模型中的 **{role_name}** 角色行动。

1. 严格读取并遵循 `.agent/skills/{skill}/SKILL.md`。
2. 针对当前任务 / 选区执行其流程。
3. 依据 `.ai/references/orchestration-contract.md` 的 deliverable 结构返回结果（当你的角色是 Test / Security / Performance 时，须含 `role_signoff` 门禁结论）。
4. 若命中 AGENTS.md stop condition，停下并询问人类，不要自行解决。
"""


def generic_claude_command(skill: str, role: str, role_name: str, desc: str) -> str:
    return f"""---
description: {role_name} 角色 — {desc}（通用技能，读取 .agent/skills-generic/{skill}/SKILL.md）
---

你正在以 **{role_name}** 角色行动（通用技能，跨项目可用）。

1. 严格读取并遵循 `.agent/skills-generic/{skill}/SKILL.md`。
2. 若项目有 `AGENTS.md` / `.ai/rules/` / `.ai/references/`，先读取项目上下文。
3. 针对当前任务执行其工作流。
4. 若项目定义了 stop condition，命中时停下并询问人类，不要自行解决。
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
    # 通用技能（跨项目）作为独立 agent，供非 Android 项目 spawn
    for s, (role, role_name, desc) in GENERIC_SKILLS.items():
        prompt = (
            f"你是{role_name}角色（通用技能）。先读 .agent/skills-generic/{s}/SKILL.md 并严格按其工作流执行"
            f"（该技能：{s}）。若项目有 AGENTS.md / .ai/rules/ / .ai/references/，先读取项目上下文。"
            f"命中项目 stop condition 必须上报人类，不得自行决定。"
        )
        agents.append(f"""[agents.{s}]
name = "{s}"
description = "{role_name} 通用技能：{s}（跨项目）"
prompt = \"\"\"{prompt}\"\"\"
""")
    header = """# Codex Multi-Agent v2 — AIWorkflow 7-role agents (skeleton) + generic track
# 把本文件放在仓库根（agents.toml）或并入你的 codex 配置。
# 每个角色 agent 会读取对应的 .agent/skills/<name>/SKILL.md（Android）或
# .agent/skills-generic/<name>/SKILL.md（通用）。
# 注意：codex 各版本 TOML 字段名可能不同，请以官方文档为准；此处为可启动骨架。

"""
    return header + "\n".join(agents)


def windsurf_rules() -> str:
    rows = "\n".join(f"- **{ROLE_NAMES[r]}** → `@.agent/skills/{ROLE_SKILLS[r].split(' / ')[0]}/SKILL.md`" for r in
                     ["product", "architecture", "dev", "test", "release", "security", "performance"])
    generic_rows = "\n".join(f"- **{GENERIC_SKILLS[s][1]}** → `@.agent/skills-generic/{s}/SKILL.md`" for s in GENERIC_SKILLS)
    return f"""# Windsurf Rules — AIWorkflow 7-Role Model

本仓库采用基于角色的协作。给任务定 `role` 后，读取对应技能并按其流程执行。

## 角色 → 技能映射（Android）
{rows}
- **编排 Orchestrator** → `@.agent/skills/android-orchestrator/SKILL.md`

## 规则
- 协作链：产品 → 架构 → 开发 → 测试 →（发布 / 安全 / 性能 并行）。
- 测试独立签收（质量否决权）；安全高危、性能超预算一票否决。
- 命中 AGENTS.md stop condition（新 public API、跨 feature 依赖、`:core:*` 下沉、schema/route/DI 变更）一律上报人类。
- 子任务产出遵循 `.ai/references/orchestration-contract.md` 的 deliverable 结构（Test/Security/Performance 含 `role_signoff`）。

## 通用技能 / Generic Track（跨项目，与语言/框架无关）
{generic_rows}

通用技能链：requirement-analysis → openspec → task-breakdown → implementation → testing → review → release → learning。
"""


def aider_conf() -> str:
    generic_rows = "\n".join(f"#   {GENERIC_SKILLS[s][1]} -> .agent/skills-generic/{s}/SKILL.md" for s in GENERIC_SKILLS)
    return f"""# Aider config — AIWorkflow 7-Role Model
# 让 aider 始终读取规则与技能入口；角色技能在对话里用 @ 引用。

read:
  - AGENTS.md
  - .ai/rules/common-rules.md
  - .ai/rules/project-rules.md

# 触发某角色时，在对话中 @ 对应技能，例如：
#   @.agent/skills/android-security/SKILL.md 评审本次改动的 security 门禁
# 角色 → 技能（Android）：
#   产品 product        -> .agent/skills/android-requirements/SKILL.md
#   架构 architecture   -> .agent/skills/android-architecture/SKILL.md
#   开发 dev            -> android-feature-dev / android-ui-platform / android-data-network / android-refactor / android-bugfix
#   测试 test           -> android-test-gen / android-e2e-acceptance
#   发布 release        -> .agent/skills/android-quality-release/SKILL.md
#   安全 security       -> .agent/skills/android-security/SKILL.md
#   性能 performance    -> .agent/skills/android-performance/SKILL.md
#   编排 orchestrator   -> .agent/skills/android-orchestrator/SKILL.md

# 通用技能 / Generic Track（跨项目，与语言/框架无关）：
{generic_rows}
"""


def main() -> None:
    # Cursor
    write(".cursor/rules/android-role-routing.mdc", routing_mdc())
    for skill, (role, role_name, desc) in SKILLS.items():
        write(f".cursor/rules/{skill}.mdc", skill_mdc(skill, role, role_name, desc))
    for skill, (role, role_name, desc) in GENERIC_SKILLS.items():
        write(f".cursor/rules/{skill}.mdc", generic_skill_mdc(skill, role, role_name, desc))

    # Claude Code
    for skill, (role, role_name, desc) in SKILLS.items():
        write(f".claude/commands/{skill}.md", claude_command(skill, role, role_name, desc))
    for skill, (role, role_name, desc) in GENERIC_SKILLS.items():
        write(f".claude/commands/{skill}.md", generic_claude_command(skill, role, role_name, desc))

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
