#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Generate cross-tool bridge files so every AI coding tool can trigger the
AIWorkflow role-based skills by role.

Loading model (see .ai/references/packs.md):
  - KERNEL `.ai/skills/kernel/*`                -> always generated (any project).
  - PACKS  `.ai/skills/packs/<stack>/*`         -> generated only for the stacks
            listed in `.ai/project/project-profile.yml` (`stacks:`).
  - If the profile is absent, fall back to generating every pack found on disk
    (legacy behavior) and print a note.

Tool model (`tools:` in `.ai/project/project-profile.yml`):
  - Only bridges for the tools the project actually uses are generated, so a
    project's root stays as clean as possible.
  - Omitted `tools:`  -> every tool (backward compatible / showcase mode).
  - Two kinds of bridge output:
      * generated - written from the tables in this script (commands / mdc / toml / ...)
      * copied    - hand-authored sources under `.ai/bridges/<tool>/` are copied
                    out verbatim, because their wording is deliberately curated
                    (WorkBuddy thin shells keep their Chinese trigger
                    descriptions; the Cursor hand rule keeps its phrasing).
    Both kinds are recorded in the manifest, so switching `tools:` prunes the
    ones that drop out of scope.

Output (only for enabled tools):
  .workbuddy/skills/<skill>/SKILL.md     <- copied from .ai/bridges/workbuddy/
  .cursor/rules/<skill>.mdc              (Cursor, auto-attach by file globs)
  .cursor/rules/android-role-routing.mdc (Cursor, always-on role model)
  .cursor/rules/android-ai-agent.mdc     <- copied from .ai/bridges/cursor/
  .claude/commands/<skill>.md            (Claude Code slash commands)
  CLAUDE.md                              (Claude Code entry)
  agents.toml                            (Codex Multi-Agent v2 agents)
  .windsurfrules                         (Windsurf rules)
  .aider.conf.yml                        (Aider config)
  .github/copilot-instructions.md        (GitHub Copilot entry)
  GEMINI.md                              (Gemini entry)

Run:  python .ai/scripts/gen_bridges.py
Re-run any time after editing the skills or changing the profile.

Keep it dependency-free (standard library only) so it runs in any environment.
"""

from collections import OrderedDict
from pathlib import Path
import json
import re

ROOT = Path(__file__).resolve().parent.parent.parent  # .../10_Projects/AIWorkflow

KERNEL_DIR = ".ai/skills/kernel"
PACKS_DIR = ".ai/skills/packs"                 # 约定：<PACKS_DIR>/<stack>/<skill>/SKILL.md
ANDROID_DIR = ".ai/skills/packs/android"
PROFILE_FILE = ".ai/project/project-profile.yml"
# 兼容老项目：升级脚本未迁移画像时，仍从旧位置读取（新位置优先）。
LEGACY_PROFILE_FILE = ".ai/project-profile.yml"
MANIFEST = ".ai/bridges-manifest.json"
BRIDGE_SRC = ".ai/bridges"                     # 手写桥接源（复制型桥接的真源）

# --- Tool gate: 只生成项目实际使用的工具桥接 ---------------------------------
# id -> (显示名, 说明)。`tools:` 缺省时全部启用（模板仓库 / 展示模式）。
TOOLS = OrderedDict([
    ("workbuddy", ("WorkBuddy", ".workbuddy/skills/ 薄壳（源：.ai/bridges/workbuddy/）")),
    ("cursor", ("Cursor", ".cursor/rules/*.mdc")),
    ("claude", ("Claude Code", ".claude/commands/*.md + CLAUDE.md")),
    ("codex", ("Codex CLI", "agents.toml")),
    ("windsurf", ("Windsurf", ".windsurfrules")),
    ("aider", ("Aider", ".aider.conf.yml")),
    ("copilot", ("GitHub Copilot", ".github/copilot-instructions.md")),
    ("gemini", ("Gemini", "GEMINI.md")),
])

# 剪枝后若变空则一并删除的桥接目录（自底向上，父目录排在子目录之后）。
# rmdir 对非空目录会失败，所以只会清掉真正的空壳——用户自己放进去的文件永远安全。
# 含 .github 是安全的：项目自己的 workflows/ 等会让它非空而免于删除。
BRIDGE_DIRS = [".workbuddy/skills", ".workbuddy", ".cursor/rules", ".cursor",
               ".claude/commands", ".claude", ".github"]

# --- Android pack: skill dir name -> (role_key, role_name_zh, short_desc) ----
# 用显式表而非 frontmatter，以保留完整的中文角色名与描述。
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

# Generic (kernel) skills: name -> (role_key, role_name_zh, short_desc)
# 这些技能与语言/框架无关，适用于后端/前端/iOS/数据/基础设施等任意项目。
GENERIC_SKILLS = {
    "api-contract-first":   ("architecture","架构 Tech Lead",      "跨栈契约先行:scope/两阶段commit/契约测试"),
    "task-router":          ("orchestrator","编排 Task Router",    "任务分流:Simple/Normal/Complex + 验证级别"),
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

# Android 七角色在编排中的列示顺序（含 orchestrator）
ANDROID_ROLE_ORDER = ["product", "architecture", "dev", "test", "release",
                       "security", "performance", "orchestrator"]

GLOBS = "**/*.kt,**/*.kts,**/*.java,**/*.xml,**/*.gradle,**/AndroidManifest.xml"

# 各能力包的触发域：Cursor `.mdc` 的 globs 用文件类型限定，
# 实现"即便生成也只在相关文件上生效"的等效条件加载。
PACK_GLOBS = {
    "android": GLOBS,
    "web": "**/*.ts,**/*.tsx,**/*.js,**/*.jsx,**/*.vue,**/*.svelte,**/*.css,**/*.scss,**/*.html",
    "backend": "**/*.py,**/*.go,**/*.rs,**/*.java,**/*.kt,**/*.rb,**/*.php,**/*.ts,**/*.sql",
    "native": "**/*.c,**/*.cc,**/*.cpp,**/*.h,**/*.hpp,**/CMakeLists.txt,**/*.mk",
    "cicd": "**/Jenkinsfile,**/Dockerfile,**/*.yml,**/*.yaml,**/*.toml",
    "ios": "**/*.swift,**/*.m,**/*.mm,**/*.plist",
}
DEFAULT_GLOBS = "**/*"

CREATED = []


# --------------------------------------------------------------------------- #
# project profile (minimal YAML subset, dependency-free)
# --------------------------------------------------------------------------- #

def parse_profile(text: str) -> dict:
    """Parse the minimal YAML subset used by .ai/project/project-profile.yml.

    Supported: `key: value`, `key: [a, b]`, and one level of `key:` + indented
    `sub: value`. Comments (`#`) and blank lines are ignored. Anything richer
    (anchors, multi-line strings, deeper nesting) is intentionally unsupported --
    keep the profile flat so no YAML dependency is needed.
    """
    data: dict = {}
    current = None
    for raw in text.splitlines():
        line = raw.split("#", 1)[0].rstrip()
        if not line.strip():
            continue
        indent = len(line) - len(line.lstrip(" "))
        key, sep, value = line.strip().partition(":")
        if not sep:
            continue
        key, value = key.strip(), value.strip()
        if indent == 0:
            if value == "":
                data[key] = OrderedDict()
                current = key
            elif value.startswith("[") and value.endswith("]"):
                data[key] = [v.strip().strip("'\"") for v in value[1:-1].split(",") if v.strip()]
                current = None
            else:
                data[key] = value.strip("'\"")
                current = None
        elif current is not None and isinstance(data.get(current), dict):
            data[current][key] = value.strip("'\"")
    return data


def read_profile() -> dict:
    path = ROOT / PROFILE_FILE
    if not path.exists():
        legacy = ROOT / LEGACY_PROFILE_FILE
        if legacy.exists():
            print(f"note: {PROFILE_FILE} not found, falling back to {LEGACY_PROFILE_FILE}")
            path = legacy
    if not path.exists():
        return {}
    return parse_profile(path.read_text(encoding="utf-8", errors="ignore"))


def any_skill_under(dir_: Path) -> bool:
    return dir_.is_dir() and any((c / "SKILL.md").exists() for c in dir_.iterdir() if c.is_dir())


def all_packs_on_disk() -> dict:
    """Fallback when no profile exists: every pack directory found on disk."""
    found = OrderedDict()
    base = ROOT / PACKS_DIR
    if base.is_dir():
        for child in sorted(base.iterdir()):
            if any_skill_under(child):
                found[child.name] = f"{PACKS_DIR}/{child.name}"
    return found


def enabled_packs(profile: dict):
    """Return OrderedDict {stack: skills_dir} for enabled packs, or None if no profile."""
    if not profile:
        return None
    stacks = profile.get("stacks") or []
    if isinstance(stacks, str):
        stacks = [stacks]
    pack_dirs = profile.get("pack_dirs") if isinstance(profile.get("pack_dirs"), dict) else {}
    result = OrderedDict()
    for stack in stacks:
        result[stack] = pack_dirs.get(stack) or f"{PACKS_DIR}/{stack}"
    return result


def enabled_tools(profile: dict):
    """Return (tool_ids, unknown_ids). `tools:` 缺省 -> 全部工具（向后兼容）。"""
    if "tools" not in profile:
        return list(TOOLS), []
    raw = profile.get("tools") or []
    if isinstance(raw, str):
        raw = [raw]
    ids, unknown = [], []
    for t in raw:
        if t in TOOLS:
            if t not in ids:
                ids.append(t)
        else:
            unknown.append(t)
    return ids, unknown


def discover_pack_skills(skills_dir: str, role_names: bool = True):
    """Read `<skills_dir>/*/SKILL.md` frontmatter -> {name: (role, role_name, desc)}."""
    base = ROOT / skills_dir
    found = OrderedDict()
    if not base.is_dir():
        return found
    for child in sorted(base.iterdir()):
        skill_md = child / "SKILL.md"
        if not (child.is_dir() and skill_md.exists()):
            continue
        fm = read_frontmatter(skill_md)
        name = fm.get("name") or child.name
        role = fm.get("role") or "dev"
        desc = (fm.get("description") or name).split(". ")[0].strip()
        if len(desc) > 60:
            desc = desc[:57] + "..."
        found[name] = (role, ROLE_NAMES.get(role, role) if role_names else role, desc)
    return found


FRONTMATTER_RE = re.compile(r"^---\s*\n(.*?)\n---\s*\n", re.S)


def read_frontmatter(path: Path) -> dict:
    fm: dict = {}
    try:
        text = path.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return fm
    m = FRONTMATTER_RE.match(text)
    if not m:
        return fm
    for line in m.group(1).splitlines():
        key, sep, value = line.partition(":")
        if sep and value.strip():
            fm[key.strip()] = value.strip().strip("'\"")
    return fm


# --------------------------------------------------------------------------- #
# writers
# --------------------------------------------------------------------------- #

def write(rel: str, text: str) -> None:
    """写桥接文件。仓库约定：入库文本统一 CRLF（避免整文件 diff 翻红）。"""
    p = ROOT / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(text.replace("\r\n", "\n").replace("\n", "\r\n").encode("utf-8"))
    CREATED.append(p.relative_to(ROOT).as_posix())


def copy_bridge(src_rel: str, dst_rel: str) -> bool:
    """把 `.ai/bridges/` 里的手写桥接源原样复制出去（统一 CRLF）。"""
    src = ROOT / src_rel
    if not src.is_file():
        return False
    write(dst_rel, src.read_text(encoding="utf-8").replace("\r\n", "\n"))
    return True


def load_manifest() -> set:
    path = ROOT / MANIFEST
    if not path.exists():
        return set()
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return set(data.get("generated", []))
    except (OSError, ValueError):
        return set()


def prune_stale(previous: set):
    """Delete bridges generated last run but out of scope this run.

    Without this, switching `stacks` (or `tools`) in the profile leaves the
    previous bridges on disk - the tools would still load them, defeating the
    whole point of conditional loading. Only manifest-listed files are ever
    removed, so hand-written files outside `.ai/bridges/` are safe.
    """
    stale = []
    current = set(CREATED)
    for raw in sorted(previous):
        rel = raw.replace("\\", "/")          # 兼容旧清单里的 Windows 分隔符
        if rel in current:
            continue
        p = ROOT / rel
        if p.is_file():
            p.unlink()
            stale.append(rel)
    return stale


def prune_empty_dirs():
    """剪枝后清掉变空的桥接目录（否则留下空壳，仍然显得乱）。

    必须**自底向上**递归清理：`.workbuddy/skills/<skill>/` 这类一层一层的
    空目录若不先删掉，上层的 `.workbuddy/skills` 就不是空的，rmdir 会失败。
    """
    removed = []
    for rel in BRIDGE_DIRS:
        base = ROOT / rel
        if not base.is_dir():
            continue
        subs = sorted((d for d in base.rglob("*") if d.is_dir()),
                      key=lambda d: len(d.parts), reverse=True)
        for sub in subs:
            try:
                if not any(sub.iterdir()):
                    sub.rmdir()
                    removed.append(sub.relative_to(ROOT).as_posix())
            except OSError:
                pass
        try:
            if not any(base.iterdir()):
                base.rmdir()
                removed.append(rel)
        except OSError:
            pass
    return removed


def save_manifest(tools) -> None:
    path = ROOT / MANIFEST
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "note": "generated by .ai/scripts/gen_bridges.py - do not edit; gitignored",
        "tools": list(tools),
        "generated": sorted(CREATED),
    }
    path.write_bytes((json.dumps(payload, ensure_ascii=False, indent=2) + "\n")
                     .replace("\n", "\r\n").encode("utf-8"))


# --------------------------------------------------------------------------- #
# generated bridges
# --------------------------------------------------------------------------- #

def skill_mdc(skill: str, role: str, role_name: str, desc: str,
              skills_dir: str = ANDROID_DIR, globs: str = GLOBS, pack: str = "android") -> str:
    return f"""---
description: {role_name} 角色 — {desc}（pack={pack}, role={role}）
globs: {globs}
alwaysApply: true
---

你正在以 AIWorkflow 七角色模型中的 **{role_name}** 角色行动。

扮演此角色时，先读取技能文件 `{skills_dir}/{skill}/SKILL.md`（不要在此内联，保持上下文精简；仅当任务需要该角色时才加载），再按其流程执行当前任务，并依据 `.ai/references/orchestration-contract.md` 的 deliverable 结构返回结果（当你的角色是 Test / Security / Performance 时，须含 `role_signoff` 门禁结论）。

若命中 AGENTS.md 的 stop condition（新 public API、跨 feature 依赖、`:core:*` 下沉、schema/route/DI 变更），上报人类，不要自行解决。
"""


def generic_skill_mdc(skill: str, role: str, role_name: str, desc: str) -> str:
    return f"""---
description: {role_name} 角色 — {desc}（内核技能，role={role}）
globs: **/*
alwaysApply: false
---

你正在以 **{role_name}** 角色行动（内核技能，跨项目可用，与语言/框架无关）。

扮演此角色时，先读取技能文件 `{KERNEL_DIR}/{skill}/SKILL.md`（不要在此内联，保持上下文精简），再按其工作流执行；若项目有 `AGENTS.md` / `.ai/rules/` / `.ai/references/`，先读取这些项目上下文再开始。

若项目定义了 stop condition（新 public API、跨模块依赖、破坏性 schema/接口变更等），命中时上报人类，不要自行解决。
"""


def routing_mdc(android_enabled: bool, packs: dict) -> str:
    android_rows = "\n".join(f"| {ROLE_NAMES[r]} | {ROLE_SKILLS[r]} |" for r in
                             ["product", "architecture", "dev", "test", "release", "security", "performance"])
    generic_rows = "\n".join(f"| {GENERIC_SKILLS[s][1]} | `{KERNEL_DIR}/{s}/SKILL.md` |" for s in GENERIC_SKILLS)

    if android_enabled:
        role_section = f"""| 角色 | 默认技能 |
|---|---|
{android_rows}

编排层：android-orchestrator（role-first 拆分+派发+汇总+门禁）。

协作链：产品 → 架构 → 开发 → 测试 →（发布 / 安全 / 性能 并行评审）。
测试独立签收（质量否决权）；安全高危、性能超预算为一票否决。命中 AGENTS.md stop condition 一律上报人类。"""
    else:
        role_section = ("本项目未启用 android 能力包；角色模型仍以内核技能为准（见下方内核技能表）。\n"
                        "命中项目 stop condition（新 public API、跨模块依赖、破坏性 schema/接口变更）一律上报人类。")

    other = [(s, d) for s, d in packs.items() if s != "android"]
    if other:
        pack_rows = "\n".join(f"| {s} | `{d}/` |" for s, d in other)
        pack_section = f"""
## 已启用的能力包 / Enabled Packs

| 能力包 | 技能目录 |
|---|---|
{pack_rows}

各包技能的触发域见对应 `.cursor/rules/<skill>.mdc` 的 `globs`。内核与能力包的边界见 `.ai/references/packs.md`。
"""
    else:
        pack_section = ""

    return f"""---
description: AIWorkflow 角色模型与 role→skill 路由（始终加载）
globs: **/*
alwaysApply: true
---

# AIWorkflow 角色模型

本仓库采用基于角色的协作：先给任务定 `role`，再去读对应的技能 `SKILL.md`。

{role_section}

## 内核技能 / Kernel Track（跨项目，与语言/框架无关）

下列技能位于 `{KERNEL_DIR}/`，适用于任意项目，流程与具体栈无关：

| 角色 | 内核技能 |
|---|---|
{generic_rows}

内核技能链：`task-router` → `requirement-analysis` → `openspec` → `task-breakdown` → `implementation` → `testing` → `review` → `release` → `learning`。
{pack_section}"""


def claude_command(skill: str, role: str, role_name: str, desc: str,
                   skills_dir: str = ANDROID_DIR, pack: str = "android") -> str:
    return f"""---
description: {role_name} 角色 — {desc}（pack={pack}，读取 {skills_dir}/{skill}/SKILL.md）
---

你正在以 AIWorkflow 角色模型中的 **{role_name}** 角色行动（能力包：{pack}）。

1. 严格读取并遵循 `{skills_dir}/{skill}/SKILL.md`。
2. 针对当前任务 / 选区执行其流程。
3. 依据 `.ai/references/orchestration-contract.md` 的 deliverable 结构返回结果（当你的角色是 Test / Security / Performance 时，须含 `role_signoff` 门禁结论）。
4. 若命中 AGENTS.md stop condition，停下并询问人类，不要自行解决。
"""


def generic_claude_command(skill: str, role: str, role_name: str, desc: str) -> str:
    return f"""---
description: {role_name} 角色 — {desc}（内核技能，读取 {KERNEL_DIR}/{skill}/SKILL.md）
---

你正在以 **{role_name}** 角色行动（内核技能，跨项目可用）。

1. 严格读取并遵循 `{KERNEL_DIR}/{skill}/SKILL.md`。
2. 若项目有 `AGENTS.md` / `.ai/rules/` / `.ai/references/`，先读取项目上下文。
3. 针对当前任务执行其工作流。
4. 若项目定义了 stop condition，命中时停下并询问人类，不要自行解决。
"""


def codex_toml(android_enabled: bool, packs: dict) -> str:
    agents = []
    if android_enabled:
        for r in ANDROID_ROLE_ORDER:
            if r == "orchestrator":
                skill = "android-orchestrator"
                skill_list = "android-orchestrator"
            else:
                skill = ROLE_SKILLS[r].split(" / ")[0]
                skill_list = ROLE_SKILLS[r]
            prompt = (
                f"你是{ROLE_NAMES[r]}角色。先读 {ANDROID_DIR}/{skill}/SKILL.md 并严格按其流程执行"
                f"（该角色对应技能：{skill_list}）。产出遵循 .ai/references/orchestration-contract.md 的 deliverable 结构"
                f"（Test/Security/Performance 角色须返回 role_signoff 门禁结论）。命中 AGENTS.md stop condition 必须上报人类，不得自行决定。"
            )
            agents.append(f"""[agents.{r}]
name = "{r}"
description = "{ROLE_NAMES[r]} 角色技能：{skill_list}"
prompt = \"\"\"{prompt}\"\"\"
""")

    # 内核技能（跨项目）
    for s, (role, role_name, desc) in GENERIC_SKILLS.items():
        prompt = (
            f"你是{role_name}角色（内核技能）。先读 {KERNEL_DIR}/{s}/SKILL.md 并严格按其工作流执行"
            f"（该技能：{s}）。若项目有 AGENTS.md / .ai/rules/ / .ai/references/，先读取项目上下文。"
            f"命中项目 stop condition 必须上报人类，不得自行决定。"
        )
        agents.append(f"""[agents.{s}]
name = "{s}"
description = "{role_name} 内核技能：{s}（跨项目）"
prompt = \"\"\"{prompt}\"\"\"
""")

    # 其他能力包技能
    for stack, skills_dir in packs.items():
        if stack == "android":
            continue
        for s, (role, role_name, desc) in discover_pack_skills(skills_dir).items():
            prompt = (
                f"你是{role_name}角色（能力包 {stack}）。先读 {skills_dir}/{s}/SKILL.md 并严格按其工作流执行。"
                f"若项目有 AGENTS.md / .ai/rules/ / .ai/references/，先读取项目上下文。"
                f"命中项目 stop condition 必须上报人类，不得自行决定。"
            )
            agents.append(f"""[agents.{s}]
name = "{s}"
description = "{role_name} 能力包技能：{s}（{stack}）"
prompt = \"\"\"{prompt}\"\"\"
""")

    header = f"""# Codex Multi-Agent v2 — AIWorkflow agents (kernel + enabled packs)
# 把本文件放在仓库根（agents.toml）或并入你的 codex 配置。
# 每个 agent 会读取对应的 SKILL.md（内核 {KERNEL_DIR}/，能力包 {PACKS_DIR}/<stack>/）。
# 生成范围由 {PROFILE_FILE} 的 `stacks` / `tools` 决定；改画像后重跑 gen_bridges.py。
# 注意：codex 各版本 TOML 字段名可能不同，请以官方文档为准；此处为可启动骨架。

"""
    return header + "\n".join(agents)


def windsurf_rules(android_enabled: bool, packs: dict) -> str:
    generic_rows = "\n".join(f"- **{GENERIC_SKILLS[s][1]}** → `@{KERNEL_DIR}/{s}/SKILL.md`" for s in GENERIC_SKILLS)

    if android_enabled:
        android_rows = "\n".join(
            f"- **{ROLE_NAMES[r]}** → `@{ANDROID_DIR}/{ROLE_SKILLS[r].split(' / ')[0]}/SKILL.md`"
            for r in ["product", "architecture", "dev", "test", "release", "security", "performance"])
        android_section = f"""## 角色 → 技能映射（Android 能力包）
{android_rows}
- **编排 Orchestrator** → `@{ANDROID_DIR}/android-orchestrator/SKILL.md`

## 规则
- 协作链：产品 → 架构 → 开发 → 测试 →（发布 / 安全 / 性能 并行）。
- 测试独立签收（质量否决权）；安全高危、性能超预算一票否决。
- 命中 AGENTS.md stop condition（新 public API、跨 feature 依赖、`:core:*` 下沉、schema/route/DI 变更）一律上报人类。
- 子任务产出遵循 `.ai/references/orchestration-contract.md` 的 deliverable 结构（Test/Security/Performance 含 `role_signoff`）。"""
    else:
        android_section = """## 规则
- 角色模型以 `.ai/skills/kernel/` 内核技能为准。
- 命中项目 stop condition（新 public API、跨模块依赖、破坏性 schema/接口变更）一律上报人类。"""

    other = [(s, d) for s, d in packs.items() if s != "android"]
    pack_section = ""
    if other:
        rows = "\n".join(f"- **{s}** 能力包（`{d}/`）" for s, d in other)
        pack_section = f"""

## 已启用的能力包 / Enabled Packs
{rows}"""

    return f"""# Windsurf Rules — AIWorkflow

本仓库采用"内核 + 能力包"组合式流程。给任务定 `role` 后，读取对应技能并按其流程执行。

{android_section}

## 内核技能 / Kernel Track（跨项目，与语言/框架无关）
{generic_rows}

内核技能链：task-router → requirement-analysis → openspec → task-breakdown → implementation → testing → review → release → learning。{pack_section}
"""


def aider_conf(android_enabled: bool, packs: dict) -> str:
    generic_rows = "\n".join(f"#   {GENERIC_SKILLS[s][1]} -> {KERNEL_DIR}/{s}/SKILL.md" for s in GENERIC_SKILLS)

    if android_enabled:
        android_block = f"""# 触发某角色时，在对话中 @ 对应技能，例如：
#   @{ANDROID_DIR}/android-security/SKILL.md 评审本次改动的 security 门禁
# 角色 → 技能（Android 能力包）：
#   产品 product        -> {ANDROID_DIR}/android-requirements/SKILL.md
#   架构 architecture   -> {ANDROID_DIR}/android-architecture/SKILL.md
#   开发 dev            -> android-feature-dev / android-ui-platform / android-data-network / android-refactor / android-bugfix
#   测试 test           -> android-test-gen / android-e2e-acceptance
#   发布 release        -> {ANDROID_DIR}/android-quality-release/SKILL.md
#   安全 security       -> {ANDROID_DIR}/android-security/SKILL.md
#   性能 performance    -> {ANDROID_DIR}/android-performance/SKILL.md
#   编排 orchestrator   -> {ANDROID_DIR}/android-orchestrator/SKILL.md"""
    else:
        android_block = """# 未启用 android 能力包，角色技能以内核为准（见下方内核技能映射）。
# 若要启用其它能力包，把 stack 写进 .ai/project/project-profile.yml 的 stacks 后重跑 gen_bridges.py。"""

    extra = ""
    other = [(s, d) for s, d in packs.items() if s != "android"]
    if other:
        rows = "\n".join(f"#   {s} -> {d}/<skill>/SKILL.md" for s, d in other)
        extra = f"\n# 已启用的能力包：\n{rows}\n"

    return f"""# Aider config — AIWorkflow (kernel + enabled packs)
# 让 aider 始终读取规则与技能入口；角色技能在对话里用 @ 引用。
# 生成范围由 {PROFILE_FILE} 的 `stacks` / `tools` 决定。

read:
  - AGENTS.md
  - .ai/rules/common-rules.md
  - .ai/project/rules/project-rules.md
  - .ai/references/task-router.md
  - .ai/references/verification-standard.md

{android_block}

# 内核技能 / Kernel Track（跨项目，与语言/框架无关）：
{generic_rows}
{extra}"""


# --- 工具入口文件（画像相关的指针；只做索引，不重复规则） -------------------

def _pack_lines(android_enabled: bool, packs: dict, path_style: str = "code") -> list:
    """能力包清单行。path_style: code -> `path/`；android 额外列出技能。"""
    lines = []
    if android_enabled:
        skills = "；".join(f"{r} {ROLE_SKILLS[r]}" for r in
                          ["product", "architecture", "dev", "test", "release", "security", "performance"])
        lines.append(f"- android 能力包（`{ANDROID_DIR}/`）：{skills}；"
                     f"编排 android-orchestrator")
    for s, d in packs.items():
        if s != "android":
            lines.append(f"- {s} 能力包（`{d}/`）")
    return lines


def claude_md(android_enabled: bool, packs: dict) -> str:
    kernel_rows = "\n".join(f"| {GENERIC_SKILLS[s][1]} | `/{s}` |" for s in GENERIC_SKILLS)
    android_block = ""
    if android_enabled:
        a_rows = "\n".join(
            f"| {ROLE_NAMES[r]} | `/{'android-orchestrator' if r == 'orchestrator' else ROLE_SKILLS[r].split(' / ')[0]}` |"
            for r in ANDROID_ROLE_ORDER)
        android_block = f"""
## 能力包 android 的角色命令

| 角色 | 命令 |
|---|---|
{a_rows}
"""
    other = [(s, d) for s, d in packs.items() if s != "android"]
    pack_note = ""
    if other:
        pack_note = "\n## 已启用的能力包\n" + "\n".join(f"- `{s}`（`{d}/`）" for s, d in other) + "\n"

    return f"""# Claude Code 指令

规则总入口是 `AGENTS.md`（本文件只做索引，不重复规则）。斜杠命令由
`.ai/scripts/gen_bridges.py` 依据 `{PROFILE_FILE}` 生成于 `.claude/commands/`。
{android_block}
## 内核技能命令（跨项目）

| 角色 | 命令 |
|---|---|
{kernel_rows}
{pack_note}
## 纪律

- 动手前先按 `/task-router` 判车道与验证级别；监督级别（OV）见 `.ai/references/model-capability.md`。
- 命中 `AGENTS.md` stop condition 时停下并询问人类，不自行决定。
- 回复默认且强制使用中文，仅专业术语保留英文。
"""


def gemini_md(android_enabled: bool, packs: dict) -> str:
    kernel_lines = "\n".join(
        f"- {GENERIC_SKILLS[s][1]}：`{KERNEL_DIR}/{s}/SKILL.md`" for s in GENERIC_SKILLS)
    pack_block = "\n".join(_pack_lines(android_enabled, packs)) or "- 本项目未启用任何能力包，仅用内核技能。"

    return f"""# Gemini 指令

规则总入口是 `AGENTS.md`（先读它，再按需读下列技能真源）。

## 能力包（按 `{PROFILE_FILE}` 的 `stacks` 加载）

{pack_block}

## 内核技能（跨项目，始终可用）

{kernel_lines}

## 纪律

- 动手前先按 `.ai/references/task-router.md` 判车道与验证级别。
- 命中项目 stop condition 时上报人类，不自行决定。
- 回复默认且强制使用中文，仅专业术语保留英文。
"""


def copilot_instructions(android_enabled: bool, packs: dict) -> str:
    kernel_lines = "\n".join(
        f"- {GENERIC_SKILLS[s][1]}：`{KERNEL_DIR}/{s}/SKILL.md`" for s in GENERIC_SKILLS)
    pack_block = "\n".join(_pack_lines(android_enabled, packs)) or "- 本项目未启用任何能力包，仅用内核技能。"

    return f"""# GitHub Copilot 指令

规则总入口是 `AGENTS.md`；本文件只做技能索引。Copilot 编排能力较弱，请按角色顺序
单 agent 扮演，且**不得省略** Test sign-off / Security / Performance 门禁自检。

## 能力包（按 `{PROFILE_FILE}` 的 `stacks` 加载）

{pack_block}

## 内核技能（跨项目）

{kernel_lines}

## 纪律

- 动手前先按 `.ai/references/task-router.md` 判车道与验证级别（Simple / Normal / Complex）。
- 命中 `AGENTS.md` stop condition 时上报人类，不自行决定。
- 回复默认且强制使用中文，仅专业术语保留英文。
"""


# --------------------------------------------------------------------------- #
# 复制型桥接：从 .ai/bridges/ 取手写真源
# --------------------------------------------------------------------------- #

def workbuddy_sources(scoped: set) -> dict:
    """`.ai/bridges/workbuddy/<skill>/SKILL.md` -> `.workbuddy/skills/<skill>/SKILL.md`。

    只复制在本次范围内的技能（内核始终在范围内；pack 技能取决于启用的 pack）。
    """
    out = OrderedDict()
    base = ROOT / BRIDGE_SRC / "workbuddy"
    if not base.is_dir():
        return out
    for child in sorted(base.iterdir()):
        if child.is_dir() and (child / "SKILL.md").is_file() and child.name in scoped:
            out[f"{BRIDGE_SRC}/workbuddy/{child.name}/SKILL.md"] = \
                f".workbuddy/skills/{child.name}/SKILL.md"
    return out


def cursor_sources(packs: dict) -> dict:
    """`.ai/bridges/cursor/*.mdc` 中，文件名以某 pack 名 + `-` 开头的，只在该 pack
    启用时才复制；其余始终复制（它们不绑定任何栈）。"""
    out = OrderedDict()
    base = ROOT / BRIDGE_SRC / "cursor"
    if not base.is_dir():
        return out
    base_packs = ROOT / PACKS_DIR
    all_stacks = sorted((d.name for d in base_packs.iterdir() if d.is_dir()),
                        key=len, reverse=True) if base_packs.is_dir() else []
    for f in sorted(base.glob("*.mdc")):
        owner = next((s for s in all_stacks if f.name.startswith(s + "-")), None)
        if owner is not None and owner not in packs:
            continue
        out[f"{BRIDGE_SRC}/cursor/{f.name}"] = f".cursor/rules/{f.name}"
    return out


# --------------------------------------------------------------------------- #
# main
# --------------------------------------------------------------------------- #

def scoped_skills(android_enabled: bool, packs: dict) -> set:
    """本次可用的技能名集合：内核（始终）+ 已启用 pack。"""
    names = set(GENERIC_SKILLS)
    if android_enabled:
        names |= set(SKILLS)
    for stack, skills_dir in packs.items():
        if stack != "android":
            names |= set(discover_pack_skills(skills_dir))
    return names


def main() -> None:
    previous = load_manifest()
    profile = read_profile()

    packs = enabled_packs(profile)
    if packs is None:
        packs = all_packs_on_disk()
        print(f"note: {PROFILE_FILE} not found -> generating all packs found on disk: "
              f"{', '.join(packs) or 'none'}")
        print(f"      create {PROFILE_FILE} with `stacks: [...]` to enable conditional loading.")
    else:
        print(f"profile: stacks = [{', '.join(packs)}]")

    tools, unknown = enabled_tools(profile)
    if unknown:
        print(f"warn: {PROFILE_FILE} 的 tools 含未知工具 id（已忽略）：{', '.join(unknown)}")
        print(f"      可用 id：{', '.join(TOOLS)}")
    print(f"tools:   [{', '.join(tools)}]  （{len(tools)}/{len(TOOLS)}）")

    android_enabled = "android" in packs

    # --- Cursor -------------------------------------------------------------
    if "cursor" in tools:
        write(".cursor/rules/android-role-routing.mdc", routing_mdc(android_enabled, packs))
        if android_enabled:
            for skill, (role, role_name, desc) in SKILLS.items():
                write(f".cursor/rules/{skill}.mdc",
                      skill_mdc(skill, role, role_name, desc, ANDROID_DIR, PACK_GLOBS["android"], "android"))
        for skill, (role, role_name, desc) in GENERIC_SKILLS.items():
            write(f".cursor/rules/{skill}.mdc", generic_skill_mdc(skill, role, role_name, desc))
        for stack, skills_dir in packs.items():
            if stack == "android":
                continue
            for skill, (role, role_name, desc) in discover_pack_skills(skills_dir).items():
                write(f".cursor/rules/{skill}.mdc",
                      skill_mdc(skill, role, role_name, desc, skills_dir,
                                PACK_GLOBS.get(stack, DEFAULT_GLOBS), stack))
        for src, dst in cursor_sources(packs).items():
            copy_bridge(src, dst)

    # --- Claude Code --------------------------------------------------------
    if "claude" in tools:
        if android_enabled:
            for skill, (role, role_name, desc) in SKILLS.items():
                write(f".claude/commands/{skill}.md",
                      claude_command(skill, role, role_name, desc, ANDROID_DIR, "android"))
        for skill, (role, role_name, desc) in GENERIC_SKILLS.items():
            write(f".claude/commands/{skill}.md", generic_claude_command(skill, role, role_name, desc))
        for stack, skills_dir in packs.items():
            if stack == "android":
                continue
            for skill, (role, role_name, desc) in discover_pack_skills(skills_dir).items():
                write(f".claude/commands/{skill}.md",
                      claude_command(skill, role, role_name, desc, skills_dir, stack))
        write("CLAUDE.md", claude_md(android_enabled, packs))

    # --- WorkBuddy（复制型：源在 .ai/bridges/workbuddy/） --------------------
    if "workbuddy" in tools:
        for src, dst in workbuddy_sources(scoped_skills(android_enabled, packs)).items():
            copy_bridge(src, dst)

    # --- Codex / Windsurf / Aider / Copilot / Gemini ------------------------
    if "codex" in tools:
        write("agents.toml", codex_toml(android_enabled, packs))
    if "windsurf" in tools:
        write(".windsurfrules", windsurf_rules(android_enabled, packs))
    if "aider" in tools:
        write(".aider.conf.yml", aider_conf(android_enabled, packs))
    if "copilot" in tools:
        write(".github/copilot-instructions.md", copilot_instructions(android_enabled, packs))
    if "gemini" in tools:
        write("GEMINI.md", gemini_md(android_enabled, packs))

    print(f"Generated {len(CREATED)} bridge file(s) "
          f"(kernel + {len(packs)} pack(s), {len(tools)} tool(s)):")
    for c in CREATED:
        print("  ", c)

    stale = prune_stale(previous)
    removed_dirs = prune_empty_dirs()
    save_manifest(tools)
    if stale:
        print(f"Pruned {len(stale)} stale bridge file(s) no longer in scope:")
        for s in stale:
            print("  -", s)
    if removed_dirs:
        print(f"Removed {len(removed_dirs)} now-empty bridge dir(s): {', '.join(removed_dirs)}")


if __name__ == "__main__":
    main()
