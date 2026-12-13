#!/usr/bin/env python3
"""detect_arch.py - Detect MVI vs MVVM architecture signals in a Kotlin/Android project.

Usage:
    python detect_arch.py [path] [--json]

Scans `.kt` / `.kts` files (skipping build / VCS / generated dirs) for MVI and MVVM
signals and prints a verdict on stdout:

    detected:MVI
    detected:MVVM
    detected:ambiguous

followed by the evidence (file:line + signal label). When no Kotlin sources are found,
or when both paradigms appear with no clear winner, the verdict is `ambiguous` and a
note reminds the caller that the project policy defaults greenfield projects to MVI
(see `.ai/project/references/architecture.md` -> Architecture Auto-Detection).

This script is referenced by:
    - .ai/project/references/architecture.md  (Architecture Auto-Detection)
    - .ai/project/rules/project-rules.md     (Architecture Style)
    - .ai/project/prompts/project.prompt.md  (Context Loading Order)

Keep it dependency-free (standard library only) so it runs in any environment.
"""

from __future__ import annotations

import json
import os
import re
import sys
from collections import OrderedDict

# Directories that never contain the "real" architecture we want to classify.
IGNORE_DIRS = {
    ".git", "build", ".gradle", ".idea", "node_modules", "captures",
    "generated", "buildSrc", ".cxx", "local", "release", ".kotlin",
}

# MVI-specific signals. These are strong indicators of an MVI-style setup.
MVI_PATTERNS = [
    ("sealed interface ...Intent", re.compile(r"sealed\s+interface\s+\w*Intent\b")),
    ("sealed interface ...Effect", re.compile(r"sealed\s+interface\s+\w*Effect\b")),
    ("reduce()", re.compile(r"\bfun\s+reduce\s*\(")),
    ("Store class/interface", re.compile(r"\b(?:class|interface)\s+\w*Store\b")),
    ("Mvi base type", re.compile(r"\bMvi(?:ViewModel|Store|State|Reducer|Processor|Model)\b|:\s*Mvi\w*")),
    ("Orbit lib", re.compile(r"import\s+org\.orbitmvi")),
    ("MVIKotlin lib", re.compile(r"import\s+com\.arkivanov\.mvikotlin")),
    ("Uniflow lib", re.compile(r"import\s+io\.uniflow")),
    ("Freeletics Reducer lib", re.compile(r"import\s+com\.freeletics")),
    ("ReKotlin lib", re.compile(r"import\s+org\.rekotlin")),
]

# MVVM signals. Some are weak (also used by MVI ViewModels); they still count,
# but a project that ONLY has MVI signals is not diluted by them.
MVVM_PATTERNS = [
    ("StateFlow", re.compile(r"\b(?:Mutable)?StateFlow\b")),
    ("LiveData", re.compile(r"\b(?:Mutable)?LiveData\b")),
    ("onEvent/handleEvent", re.compile(r"\bfun\s+(?:onEvent|handleEvent)\s*\(")),
    ("sealed interface ...UiEvent", re.compile(r"sealed\s+interface\s+\w*UiEvent\b")),
    ("ViewModel base", re.compile(r"\bclass\s+\w*ViewModel\b|:\s*\w*ViewModel\s*\(")),
    ("viewModelScope", re.compile(r"\bviewModelScope\b")),
]

MAX_EVIDENCE = 50  # cap printed evidence per side to keep output readable


def _iter_kt_files(root: str):
    if os.path.isfile(root):
        if root.endswith((".kt", ".kts")):
            yield root
        return
    for dirpath, dirnames, filenames in os.walk(root):
        # prune ignored directories in-place
        dirnames[:] = [d for d in dirnames if d not in IGNORE_DIRS]
        for fn in filenames:
            if fn.endswith((".kt", ".kts")):
                yield os.path.join(dirpath, fn)


def scan(root: str):
    mvi_hits: "OrderedDict[tuple, None]" = OrderedDict()
    mvvm_hits: "OrderedDict[tuple, None]" = OrderedDict()
    scanned = 0
    for path in _iter_kt_files(root):
        try:
            with open(path, "r", encoding="utf-8", errors="ignore") as fh:
                lines = fh.readlines()
        except OSError:
            continue
        scanned += 1
        for lineno, line in enumerate(lines, 1):
            for label, pat in MVI_PATTERNS:
                if pat.search(line):
                    mvi_hits[(path, lineno, label)] = None
                    break
            for label, pat in MVVM_PATTERNS:
                if pat.search(line):
                    mvvm_hits[(path, lineno, label)] = None
                    break
    return scanned, list(mvi_hits.keys()), list(mvvm_hits.keys())


def decide(mvi: list, mvvm: list) -> str:
    if not mvi and not mvvm:
        return "ambiguous"
    if mvi and not mvvm:
        return "MVI"
    if mvvm and not mvi:
        return "MVVM"
    return "ambiguous"  # both present -> genuine conflict, require human confirmation


def _short(path: str, root: str) -> str:
    try:
        return os.path.relpath(path, root)
    except ValueError:
        return path


def main(argv: list) -> int:
    root = "."
    as_json = False
    for arg in argv[1:]:
        if arg == "--json":
            as_json = True
        elif not arg.startswith("-"):
            root = arg

    if not os.path.exists(root):
        sys.stderr.write(f"path not found: {root}\n")
        return 2

    scanned, mvi, mvvm = scan(root)
    verdict = decide(mvi, mvvm)

    note = ""
    if not scanned:
        note = ("No Kotlin sources found under the scanned path. "
                "Per project policy (greenfield default MVI), set "
                "Architecture style = detected:MVI unless the user overrides.")
    elif verdict == "ambiguous" and (mvi and mvvm):
        note = ("Both MVI and MVVM signals present with no clear winner. "
                "Confirm the intended paradigm with the user before recording "
                "Architecture style; do not switch an already-recorded value silently.")

    if as_json:
        payload = {
            "verdict": verdict,
            "scanned_files": scanned,
            "mvi": {
                "count": len(mvi),
                "signals": [{"file": _short(p, root), "line": ln, "label": lab}
                            for (p, ln, lab) in mvi[:MAX_EVIDENCE]],
            },
            "mvvm": {
                "count": len(mvvm),
                "signals": [{"file": _short(p, root), "line": ln, "label": lab}
                            for (p, ln, lab) in mvvm[:MAX_EVIDENCE]],
            },
            "note": note,
        }
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        print(f"detected:{verdict}")
        print(f"scanned: {scanned} Kotlin file(s) under {root}")
        print(f"MVI signals ({len(mvi)}):")
        if mvi:
            for p, ln, lab in mvi[:MAX_EVIDENCE]:
                print(f"  - {_short(p, root)}:{ln}  {lab}")
        else:
            print("  (none)")
        print(f"MVVM signals ({len(mvvm)}):")
        if mvvm:
            for p, ln, lab in mvvm[:MAX_EVIDENCE]:
                print(f"  - {_short(p, root)}:{ln}  {lab}")
        else:
            print("  (none)")
        if note:
            print(f"note: {note}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
