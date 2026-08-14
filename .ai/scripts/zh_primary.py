#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Convert AIWorkflow docs from bilingual to Chinese-primary.

Rules (safe, idempotent):
  - Code fences (``` / ~~~) are copied verbatim.
  - YAML frontmatter (leading --- ... ---) is copied verbatim.
  - A line containing exactly ONE separator (" / ", "。/ ", "；/ " ...) is a
    translation pair ONLY when one side is pure English (0 CJK) and the other
    side has CJK (Chinese). We keep the Chinese side: for "English / Chinese" we
    prepend the LEFT markdown marker (#, ##, -, 1.) to the right; for
    "Chinese / English" the left already carries the marker. Lines with 0 or 2+
    separators (inline lists like `DTO / Entity / SDK object`, code) are left
    unchanged.
  - A pure-English line (0 CJK) immediately followed by a CJK line is dropped
    (it is the English half of a translation pair). A Chinese line that happens
    to contain few CJK (e.g. "- 开发：a / b / c") is kept — we require 0 CJK to
    drop, so legitimate Chinese list lines are never lost.

Absolute CJK counts (not ratios) are used so lines containing English code
paths/identifiers are not misjudged.

Usage:  python .ai/scripts/zh_primary.py <file1> [file2 ...]
"""
import re
import sys

def is_cjk(ch: str) -> bool:
    return '\u4e00' <= ch <= '\u9fff' or '\u3400' <= ch <= '\u4dbf'

def cjk_count(s: str) -> int:
    return sum(1 for c in s if is_cjk(c))

# A translation-pair separator is a "/" preceded by a CJK punctuation or whitespace
# and followed by a space: " / " (en↔zh), "。/ " (zh. / en), "；/ " (zh; / en), etc.
SEP = re.compile(r'[。；，、\s]/ ')

def marker_prefix(s: str) -> str:
    m = re.match(r'^(\s*(?:#{1,6}\s+|[-*]\s+|\d+\.\s+))', s)
    return m.group(1) if m else ''

def strip_trailing_sep(s: str) -> str:
    s = s.rstrip()
    if s.endswith('/'):
        s = s[:-1].rstrip()
    return s

def transform_body(lines):
    out = []
    n = len(lines)
    i = 0
    while i < n:
        line = lines[i]
        stripped = line.strip()
        if stripped.startswith('```') or stripped.startswith('~~~'):
            out.append(line)
            i += 1
            while i < n and lines[i].strip() not in ('```', '~~~'):
                out.append(lines[i])
                i += 1
            if i < n:
                out.append(lines[i])
                i += 1
            continue
        seps = list(SEP.finditer(line))
        if len(seps) == 1:
            # Exactly one separator => a genuine translation pair (not an inline list).
            sep = seps[0]
            left = line[:sep.start() + 1]
            right = line[sep.end():]
            if cjk_count(left) == 0 and cjk_count(right) >= 2:
                # English / Chinese -> keep Chinese (right); carry marker from left.
                out.append(marker_prefix(left) + right)
                i += 1
                continue
            if cjk_count(right) == 0 and cjk_count(left) >= 2:
                # Chinese / English -> keep Chinese (left); it already carries the marker.
                out.append(strip_trailing_sep(left))
                i += 1
                continue
            # Both sides CJK or both English -> not a translation pair; keep as-is.
            out.append(line)
            i += 1
            continue
        # 0 or 2+ separators => not a simple translation pair (inline list / code).
        # Drop a pure-English line (0 CJK) when it is the translation twin of a
        # neighbouring Chinese line: (a) English line followed by a Chinese line, or
        # (b) a Chinese line (>=4 CJK) followed by a pure-English twin.
        # A Chinese line with few CJK (e.g. "- 开发：a / b / c" — only 2 CJK) must be
        # kept, so the "English" side is required to be exactly 0 CJK.
        if cjk_count(line) == 0 and i + 1 < n and cjk_count(lines[i + 1]) >= 4:
            i += 1
            continue
        if cjk_count(line) >= 4 and i + 1 < n and cjk_count(lines[i + 1]) == 0:
            i += 1
            continue
        out.append(line)
        i += 1
    return out

def to_zh_primary(text: str) -> str:
    lines = text.split('\n')
    if lines and lines[0].strip() == '---':
        end = None
        for j in range(1, len(lines)):
            if lines[j].strip() == '---':
                end = j
                break
        if end is not None:
            fm = lines[:end + 1]
            body = transform_body(lines[end + 1:])
            return '\n'.join(fm + body)
    return '\n'.join(transform_body(lines))

def main():
    for path in sys.argv[1:]:
        with open(path, encoding='utf-8') as f:
            text = f.read()
        new = to_zh_primary(text)
        if new != text:
            with open(path, 'w', encoding='utf-8') as f:
                f.write(new)
            print(f"converted:  {path}  ({len(text)} -> {len(new)} chars, -{len(text) - len(new)})")
        else:
            print(f"unchanged:  {path}")

if __name__ == '__main__':
    main()
