#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""detect_stack.py - Detect technology stacks (capability packs) in a project.

Usage:
    python detect_stack.py [path] [--json]

Scans the repository for stack signals and prints a verdict on stdout:

    detected:android,native
    evidence:
      settings.gradle.kts: android (android gradle settings)
      app/src/main/AndroidManifest.xml: android (android manifest)
      libs/opencv/src/main/cpp/CMakeLists.txt: native (native build script)
    candidates (weak signal only - confirm before enabling):
      backend: pytest suite files (12 files)
    suggested profile:
      stacks: [android, native]

Signal policy:
  - Strong signals (manifest / build files / workflow dirs) decide `stacks`.
  - Weak signals (source-file extension counts) only ever produce `candidates`,
    never auto-enable a pack - extension counts are too easy to misread.
  - Evidence is deduplicated (one example per signal kind) so the output stays
    readable in large multi-module repos.
  - Vendored third-party sources and AIWorkflow's own machinery (`.ai/`, and the
    bridge output dirs `.workbuddy/` / `.claude/` / `.cursor/`) are excluded from
    scanning.

This script is READ-ONLY: it never writes `.ai/project/project-profile.yml`. It only produces a
suggestion for a human to confirm, then the confirmed result is written into
`.ai/project/project-profile.yml` (`stacks`) with an updated `last_verified`.

Why human confirmation is required: guessing the stack from signals alone can be wrong
(e.g. a repo with `package.json` may be a backend service, a web app, or both). The
profile is the single source of truth for which capability packs are loaded, so it must
be an explicit declaration - never inferred at runtime.

Referenced by:
    - .ai/references/packs.md         (Kernel & Packs)
    - .ai/references/task-router.md   (Step 0: read project profile)
    - .ai/project/project-profile.yml         (stacks field)

Keep it dependency-free (standard library only) so it runs in any environment.
Mirrors the design of .ai/scripts/detect_arch.py.
"""

from __future__ import annotations

import json
import os
import re
import sys
from collections import OrderedDict

IGNORE_DIRS = {
    ".git", "build", ".gradle", ".idea", "node_modules", "captures",
    "generated", "buildSrc", ".cxx", "local", "release", ".kotlin",
    "dist", "out", "target", "vendor", "__pycache__", ".venv", "venv",
    ".next", ".nuxt", "coverage", "Pods", ".terraform",
    # AIWorkflow 模板自身的机制目录：里面的脚本/配置不代表"项目技术栈"，
    # 否则模板仓库会被自己的 .ai/scripts/*.py 误判成 backend。
    # 注意：不能忽略 .github —— .github/workflows 是 cicd 的强信号。
    ".ai", ".workbuddy", ".claude", ".cursor",
    # 三方 vendored 源码：不代表本项目技术栈（如 libs/opencv/.../thirdparty/opencv/*.hpp）
    "thirdparty", "third_party", "3rdparty",
}

MAX_FILES_SCANNED = 40000

# --- Strong signals: filename alone is enough --------------------------------
STRONG_FILES = {
    "settings.gradle": ("android", "android gradle settings"),
    "settings.gradle.kts": ("android", "android gradle settings"),
    "AndroidManifest.xml": ("android", "android manifest"),
    "vite.config.js": ("web", "vite config"),
    "vite.config.ts": ("web", "vite config"),
    "next.config.js": ("web", "next.js config"),
    "next.config.mjs": ("web", "next.js config"),
    "nuxt.config.ts": ("web", "nuxt config"),
    "angular.json": ("web", "angular config"),
    "go.mod": ("backend", "go module"),
    "pom.xml": ("backend", "maven project"),
    "requirements.txt": ("backend", "python dependencies"),
    "pyproject.toml": ("backend", "python project"),
    "Cargo.toml": ("backend", "rust crate"),
    "Gemfile": ("backend", "ruby dependencies"),
    "composer.json": ("backend", "php dependencies"),
    "Jenkinsfile": ("cicd", "jenkins pipeline"),
    "azure-pipelines.yml": ("cicd", "azure pipeline"),
    "CMakeLists.txt": ("native", "native build script"),
    "Android.mk": ("native", "ndk build script"),
    "Podfile": ("ios", "cocoapods manifest"),
}

STRONG_DIRS = {
    ".github/workflows": ("cicd", "github actions workflows"),
    ".circleci": ("cicd", "circleci config"),
    "jniLibs": ("native", "prebuilt native libraries"),
    "src/main/cpp": ("native", "android ndk sources"),
}

# --- Content signals: (filename_prefix, regex, stack, label) -----------------
CONTENT_SIGNALS = [
    ("build.gradle", r"com\.android\.(application|library)", "android", "android gradle plugin"),
    ("package.json", r'"(react|react-dom|vue|svelte|next|nuxt|@angular/core|vite|solid-js)"', "web", "web framework dependency"),
    ("package.json", r'"(express|fastify|koa|@nestjs/core|hapi)"', "backend", "server framework dependency"),
    ("pom.xml", r"spring-boot", "backend", "spring boot"),
    ("pyproject.toml", r"(fastapi|django|flask)", "backend", "python web framework"),
    ("go.mod", r"(gin-gonic|echo|fiber)", "backend", "go web framework"),
]

# --- Weak signals: extension counts (need >= 3 to stand alone) ---------------
# 只放"归属相对明确"的扩展名。`.java` 同时属于 Android 与后端，归属模糊，
# 因此不入表——Android 侧已有 manifest / settings.gradle 强信号覆盖。
WEAK_EXT = {
    ".kt": ("android", "kotlin sources"),
    ".kts": ("android", "kotlin scripts"),
    ".tsx": ("web", "tsx components"),
    ".jsx": ("web", "jsx components"),
    ".swift": ("ios", "swift sources"),
    ".c": ("native", "c sources"),
    ".cc": ("native", "c++ sources"),
    ".cpp": ("native", "c++ sources"),
    ".go": ("backend", "go sources"),
    ".rs": ("backend", "rust sources"),
    ".py": ("backend", "python sources"),
}

WEAK_THRESHOLD = 3


def iter_files(root: str):
    scanned = 0
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in IGNORE_DIRS and not d.startswith(".git")]
        for name in filenames:
            scanned += 1
            if scanned > MAX_FILES_SCANNED:
                return
            yield os.path.join(dirpath, name)


def read_text_head(path: str, limit: int = 65536) -> str:
    try:
        with open(path, "r", encoding="utf-8", errors="ignore") as fh:
            return fh.read(limit)
    except OSError:
        return ""


def detect(root: str):
    root = os.path.abspath(root)
    hits = []            # (stack, label, relpath) - deduplicated for readability
    weak = OrderedDict()  # stack -> [label, count]
    seen_files = set()   # (stack, basename) - one example per signal file kind
    seen_dirs = set()    # (stack, dir)    - one example per strong signal dir

    for path in iter_files(root):
        rel = os.path.relpath(path, root).replace(os.sep, "/")
        name = os.path.basename(path)

        if name in STRONG_FILES:
            stack, label = STRONG_FILES[name]
            if (stack, name) not in seen_files:
                seen_files.add((stack, name))
                hits.append((stack, label, rel))
            continue

        for d, (stack, label) in STRONG_DIRS.items():
            if ("/" + d + "/") in ("/" + rel):
                if (stack, d) not in seen_dirs:
                    seen_dirs.add((stack, d))
                    hits.append((stack, label, rel))
                break

        for prefix, pattern, stack, label in CONTENT_SIGNALS:
            if name == prefix or name.startswith(prefix):
                if re.search(pattern, read_text_head(path)):
                    if (stack, name) not in seen_files:
                        seen_files.add((stack, name))
                        hits.append((stack, label, rel))

        ext = os.path.splitext(name)[1].lower()
        if ext in WEAK_EXT:
            stack, label = WEAK_EXT[ext]
            entry = weak.setdefault(stack, [label, 0])
            entry[1] += 1

    stacks = OrderedDict()
    for stack, label, rel in hits:
        stacks.setdefault(stack, []).append((label, rel))

    candidates = OrderedDict()
    for stack, (label, count) in weak.items():
        if stack not in stacks and count >= WEAK_THRESHOLD:
            candidates[stack] = (label, count)

    return stacks, hits, candidates


def main() -> None:
    args = [a for a in sys.argv[1:] if a != "--json"]
    as_json = "--json" in sys.argv[1:]
    root = args[0] if args else "."

    stacks, hits, candidates = detect(root)
    names = list(stacks.keys())

    if as_json:
        print(json.dumps({
            "root": os.path.abspath(root),
            "stacks": names,
            "evidence": [{"stack": s, "label": lb, "file": f} for s, lb, f in hits],
            "candidates": [{"stack": s, "label": lb, "count": c}
                           for s, (lb, c) in candidates.items()],
            "needs_human_confirmation": True,
        }, ensure_ascii=False, indent=2))
        return

    if names:
        print("detected:" + ",".join(names))
    else:
        print("detected:unknown")

    if hits:
        print("evidence:")
        for stack, label, rel in hits[:40]:
            print("  %s: %s (%s)" % (rel, stack, label))
        if len(hits) > 40:
            print("  ... (%d more)" % (len(hits) - 40))

    if candidates:
        print("candidates (weak signal only - confirm before enabling):")
        for stack, (label, count) in candidates.items():
            print("  %s: %s (%d files)" % (stack, label, count))

    if names:
        print("suggested profile:")
        print("  stacks: [%s]" % ", ".join(names))
    elif candidates:
        print("suggested profile (low confidence - weak signals only):")
        print("  stacks: [%s]   # confirm before enabling" % ", ".join(candidates.keys()))
    else:
        print("note: no known stack signal found. Fill `stacks` in .ai/project/project-profile.yml")
        print("      manually, or add a new capability pack if this is a new stack.")

    print("note: this script is read-only. Confirm the result, then write `stacks` into")
    print("      .ai/project/project-profile.yml and update `last_verified` (see .ai/references/packs.md).")


if __name__ == "__main__":
    main()
