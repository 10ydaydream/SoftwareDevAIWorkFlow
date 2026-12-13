#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""AIWorkflow 模型能力先验同步 / Model capability prior sync

读 .ai/model-sources.yml 登记的公开榜单，抽取 .ai/project/model-profile.yml 关注模型
（watchlist）的基准分数，按**百分位**折算成六轴能力先验，产出 .ai/model-catalog.yml。

设计约束：
  - 只用标准库（与 detect_stack.py / gen_bridges.py 一致，零依赖）。
  - 只读外部榜单、只写 .ai/model-catalog.yml，不碰任何项目源码。
  - 榜单只是**先验**：自报分数（source=self_reported）封顶 medium；
    本项目实测证据优先（见 .ai/references/model-capability.md 第 2、6 节）。
  - 用百分位而非绝对分数：基准分数逐年通胀，绝对阈值会随时间失效。
  - 单源失败隔离：某个源抓不到不影响其它源，失败如实写进报告，**绝不伪造数据**。

用法：
    python .ai/scripts/model_sync.py             # 抓取 + 写 catalog + 打印摘要
    python .ai/scripts/model_sync.py --offline    # 只用本地覆盖源（内网 / 离线）
    python .ai/scripts/model_sync.py --check      # 只报告，不写文件
    python .ai/scripts/model_sync.py --json       # 机器可读摘要（供自动化 / CI）

退出码：0 正常（含部分源失败）；1 配置缺失或全部源失败。
"""

import json
import os
import re
import sys
import urllib.error
import urllib.request
from collections import OrderedDict
from datetime import datetime, timedelta, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))          # .../10_Projects/AIWorkflow

SOURCES_FILE = ".ai/model-sources.yml"
PROFILE_FILE = ".ai/project/model-profile.yml"
LEGACY_PROFILE_FILE = ".ai/model-profile.yml"   # 老项目升级兼容：新位置优先
CATALOG_FILE = ".ai/model-catalog.yml"

TZ = timezone(timedelta(hours=8))
UA = "Mozilla/5.0 (compatible; AIWorkflow-model-sync/1.0)"

# 百分位分档阈值
HIGH_PCT = 0.75
MEDIUM_PCT = 0.35

# 未映射指标的报告门槛：至少这么多模型有数据才值得列出（避免噪音）
UNMAPPED_MIN_MODELS = 8


# --- 最小 YAML 子集 --------------------------------------------------------

def _strip_comment(line: str) -> str:
    s = line.rstrip()
    if s.lstrip().startswith("#"):
        return ""
    # 只去掉"空白 + #"起的注释，避免误伤 URL 里的 #
    m = re.search(r"\s#", s)
    return s[:m.start()] if m else s


def _scalar(v: str):
    v = v.strip()
    if v.startswith("[") and v.endswith("]"):
        inner = v[1:-1].strip()
        if not inner:
            return []
        return [x.strip().strip("\"'") for x in inner.split(",")]
    if len(v) >= 2 and v[0] == v[-1] and v[0] in "\"'":
        return v[1:-1]
    return v


def parse_min_yaml(text: str) -> "OrderedDict":
    """解析最小 YAML 子集：顶层键 → 一层嵌套（标量 / 行内列表）。"""
    out = OrderedDict()
    cur = None
    for raw in text.splitlines():
        line = _strip_comment(raw)
        if not line.strip():
            continue
        indent = len(line) - len(line.lstrip())
        if indent == 0:
            key, _, val = line.partition(":")
            key, val = key.strip(), val.strip()
            if not key:
                continue
            if val == "":
                cur = OrderedDict()
                out[key] = cur
            else:
                cur = None
                out[key] = _scalar(val)
        elif cur is not None:
            key, _, val = line.strip().partition(":")
            cur[key.strip()] = _scalar(val)
    return out


def read_text(path: str) -> str:
    with open(path, "r", encoding="utf-8", errors="replace") as fh:
        return fh.read()


# --- 抓取 ------------------------------------------------------------------

def fetch(url: str, timeout: int = 35) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "*/*"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        raw = resp.read()
    for enc in ("utf-8", "latin-1"):
        try:
            return raw.decode(enc)
        except UnicodeDecodeError:
            continue
    return raw.decode("utf-8", "replace")


# --- 解析器：各榜单形态 -----------------------------------------------------

def rsc_payload(html: str) -> str:
    """拼接 Next.js RSC 载荷（self.__next_f.push）并反转义。"""
    chunks = re.findall(
        r'self\.__next_f\.push\(\[1,\s*"((?:[^"\\]|\\.)*)"\s*\]\)', html, re.S)
    if not chunks:
        return ""
    joined = "".join(chunks)
    try:
        return json.loads('"' + joined + '"')
    except Exception:
        return joined.encode("utf-8", "ignore").decode("unicode_escape", "replace")


def _json_at(text: str, start: int):
    """从 start 处的 '{' 起做括号配平，返回解析后的对象（跳过字符串内的括号）。"""
    if start >= len(text) or text[start] != "{":
        return None
    depth = 0
    i = start
    in_str = False
    esc = False
    while i < len(text):
        ch = text[i]
        if in_str:
            if esc:
                esc = False
            elif ch == "\\":
                esc = True
            elif ch == '"':
                in_str = False
        else:
            if ch == '"':
                in_str = True
            elif ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0:
                    break
        i += 1
    try:
        return json.loads(text[start:i + 1])
    except Exception:
        return None


def parse_next_rsc(text: str):
    """llm-stats 形态：按模型抽取 benchmark_results。"""
    payload = rsc_payload(text) or text
    recs = OrderedDict()
    for m in re.finditer(r'"benchmark_results"\s*:\s*', payload):
        obj = _json_at(payload, m.end())
        if not isinstance(obj, dict):
            continue
        head = payload[max(0, m.start() - 3000):m.start()]
        names = re.findall(r'"model_name"\s*:\s*"((?:[^"\\]|\\.)*)"', head)
        if not names:
            continue
        try:
            name = json.loads('"' + names[-1] + '"')
        except Exception:
            continue
        slot = recs.setdefault(name, {})
        for bid, val in obj.items():
            if isinstance(val, dict) and isinstance(val.get("score"), (int, float)):
                grade = "verified" if val.get("verified") else "self_reported"
                src = str(val.get("source", "")).lower()
                if "self" not in src and src:
                    grade = "verified"
                slot[bid] = {"score": float(val["score"]), "grade": grade}
    return recs, {}


def parse_yaml_list(text: str):
    """Aider polyglot 形态：YAML 列表，取每个模型最高的 pass_rate_2（%）。"""
    recs = OrderedDict()
    model = None
    dates = []
    for line in text.splitlines():
        key, _, val = line.partition(":")
        key, val = key.strip().lstrip("- ").strip(), val.strip().strip("\"'")
        if key == "model":
            model = val
        elif key == "dirname":
            d = re.match(r"^(\d{4}-\d{2}-\d{2})", val)
            if d:
                dates.append(d.group(1))
        elif key in ("pass_rate_2", "pass_rate_1") and model:
            try:
                score = float(val) / 100.0
            except ValueError:
                continue
            bench = "aider-polyglot" if key == "pass_rate_2" else "aider-polyglot-1try"
            slot = recs.setdefault(model, {})
            prev = slot.get(bench)
            if prev is None or score > prev["score"]:
                slot[bench] = {"score": score, "grade": "self_reported"}
    meta = {"content_as_of": max(dates) if dates else None}
    return recs, meta


def parse_local_file(path: str):
    """本地覆盖：model_<id> 块 → display_name + 指标标量。"""
    recs = OrderedDict()
    if not os.path.isfile(path):
        return recs, {"content_as_of": None}
    doc = parse_min_yaml(read_text(path))
    latest = None
    for key, block in doc.items():
        if not key.startswith("model_") or not isinstance(block, dict):
            continue
        name = str(block.get("display_name") or key[6:])
        grade = str(block.get("evidence_grade") or "self_reported").strip()
        as_of = str(block.get("as_of") or "").strip()
        if as_of and (latest is None or as_of > latest):
            latest = as_of
        slot = recs.setdefault(name, {})
        for bid, val in block.items():
            if bid in ("display_name", "as_of", "evidence_grade"):
                continue
            try:
                slot[bid] = {"score": float(val), "grade": grade}
            except (TypeError, ValueError):
                continue
    return recs, {"content_as_of": latest}


ADAPTERS = {
    "next_rsc": parse_next_rsc,
    "yaml_list": parse_yaml_list,
}


def run_source(sid: str, spec: dict):
    kind = str(spec.get("kind", "")).strip()
    target = str(spec.get("url", "")).strip()
    if not kind or not target:
        raise ValueError("source 缺少 kind 或 url")
    if kind == "local_file":
        return parse_local_file(os.path.join(ROOT, target))
    if kind not in ADAPTERS:
        raise ValueError("未知 kind: %s" % kind)
    return ADAPTERS[kind](fetch(target))


# --- 折算 ------------------------------------------------------------------

def norm(s: str) -> str:
    return re.sub(r"[^a-z0-9]", "", s.lower())


def percentile(score: float, dist) -> float:
    if not dist:
        return 0.0
    below = sum(1 for x in dist if x <= score)
    return below / float(len(dist))


def rate(pct) -> str:
    """百分位 → 三档。**不在此处做自报封顶**：
    封顶是「trust 计算规则」（model-capability.md 第 6 节），
    由 Router 在折算 trust 时施加；catalog 保留未封顶的区分度，
    以便同时用于选型比较。"""
    if pct is None:
        return "unknown"
    if pct >= HIGH_PCT:
        return "high"
    if pct >= MEDIUM_PCT:
        return "medium"
    return "low"


def merge_into(dst, recs, origin):
    for name, benches in recs.items():
        slot = dst.setdefault(name, {})
        for bid, rec in benches.items():
            cur = slot.get(bid)
            if cur is None or rec["score"] > cur["score"]:
                slot[bid] = dict(rec, origin=origin)


def build_catalog(per_model, axis_map, watchlist):
    dists = OrderedDict()
    for benches in per_model.values():
        for bid, rec in benches.items():
            dists.setdefault(bid, []).append(rec["score"])

    mapped_bench = set(axis_map.keys())
    unmapped = sorted(((b, len(v)) for b, v in dists.items() if b not in mapped_bench),
                      key=lambda t: (-t[1], t[0]))

    models = OrderedDict()
    unmatched = []
    for pat in watchlist:
        npat = norm(pat)
        hits = [m for m in per_model if npat in norm(m)]
        if not hits:
            unmatched.append(pat)
            continue
        scored = []
        for name in hits:
            pcts = {}
            for bid, rec in per_model[name].items():
                if bid in mapped_bench:
                    pcts[bid] = percentile(rec["score"], dists.get(bid, []))
            scored.append((sum(pcts.values()) / len(pcts) if pcts else 0.0, name, pcts))
        scored.sort(key=lambda t: (-t[0], t[1]))
        for total, name, pcts in scored[:3]:
            benches = per_model[name]
            axis_pcts = OrderedDict()
            for bid, pct in pcts.items():
                axis_pcts.setdefault(axis_map[bid], []).append(pct)
            axis_prior = OrderedDict()
            for axis, vals in sorted(axis_pcts.items()):
                axis_prior[axis] = rate(sum(vals) / len(vals))
            models[name] = OrderedDict([
                ("matched_pattern", pat),
                ("evidence_grade", "verified" if all(
                    b["grade"] == "verified" for b in benches.values()) else "self_reported"),
                ("benchmarks", OrderedDict(
                    (b, round(benches[b]["score"], 4)) for b in sorted(benches)
                    if b in mapped_bench)),
                ("percentiles", OrderedDict(
                    (b, round(p, 4)) for b, p in sorted(pcts.items()))),
                ("axis_prior", axis_prior),
                ("origin", sorted(set(b.get("origin", "?") for b in benches.values()))),
            ])
    return models, unmapped, unmatched, dists


# --- 输出 ------------------------------------------------------------------

def yml_quote(v) -> str:
    s = str(v)
    return '"%s"' % s.replace("\\", "\\\\").replace('"', '\\"') if \
        (s == "" or s[0] in "-?:,[]{}#&*!|>'\"%@`" or ": " in s or s != s.strip()) else s


def emit_catalog(now, refresh_days, stale_after, default_trust,
                 status, models, unmapped, unmatched):
    L = []
    add = L.append
    add("# 模型能力先验目录 / Model capability catalog —— **自动生成，请勿手工编辑**")
    add("#")
    add("# 生成者：.ai/scripts/model_sync.py")
    add("# 源登记：.ai/model-sources.yml    口径：.ai/references/model-capability.md")
    add("#")
    add("# 读法：本文件只是**外部先验**。本项目实测证据（.ai/project/model-profile.yml 的探测与")
    add("# incidents）优先于本文件。折算 trust 时，evidence_grade 为 self_reported 的")
    add("# 轴先验封顶 medium（此处 axis_prior 不封顶，以保留选型所需的区分度）。")
    add("# 目录过期（见 stale_after_days）按最保守方向处理。")
    add("")
    add("catalog_version: 1")
    add("generated_at: %s" % now.strftime("%Y-%m-%dT%H:%M:%S%z"))
    add("refresh_interval_days: %d" % refresh_days)
    add("stale_after_days: %d" % stale_after)
    add("default_trust: %s" % default_trust)
    add("")
    add("sources:")
    for st in status:
        add("  - id: %s" % st["id"])
        add("    status: %s" % st["status"])
        for k in ("label", "kind", "models", "content_as_of", "reason"):
            if st.get(k) not in (None, ""):
                add("    %s: %s" % (k, yml_quote(st[k])))
    add("")
    if models:
        add("models:")
        for name, m in models.items():
            add("  %s:" % yml_quote(name))
            add("    matched_pattern: %s" % yml_quote(m["matched_pattern"]))
            add("    evidence_grade: %s" % m["evidence_grade"])
            add("    origin: [%s]" % ", ".join(m["origin"]))
            add("    benchmarks:")
            for b, v in m["benchmarks"].items():
                add("      %s: %s" % (yml_quote(b), v))
            add("    percentiles:")
            for b, v in m["percentiles"].items():
                add("      %s: %s" % (yml_quote(b), v))
            add("    axis_prior:")
            for a, v in m["axis_prior"].items():
                add("      %s: %s" % (yml_quote(a), v))
    else:
        add("models: {}")
    add("")
    shown = [(b, n) for b, n in unmapped if n >= UNMAPPED_MIN_MODELS]
    if shown:
        add("unmapped_benchmarks:   # 有数据但未折算（见 model-sources.yml 的 axis_map）")
        for b, n in shown:
            add("  %s: %d" % (yml_quote(b), n))
    else:
        add("unmapped_benchmarks: {}")
    add("unmatched_patterns: [%s]" % ", ".join(yml_quote(p) for p in unmatched))
    add("")
    add("notes:")
    add("  - 榜单仅覆盖 stack_correctness / long_context_topology / tool_loop 三条轴。")
    add("  - instruction_adherence / verification_rigor / change_minimality 无公开榜单，")
    add("    只能靠 .ai/project/model-profile.yml 的探测与 incidents 评定，不能从本文件推断。")
    add("  - 本文件不构成对某个模型的「结论」，只提供冷启动先验。")
    return "\n".join(L) + "\n"


def main() -> int:
    args = sys.argv[1:]
    offline = "--offline" in args
    as_json = "--json" in args
    check = "--check" in args

    src_path = os.path.join(ROOT, SOURCES_FILE)
    prof_path = os.path.join(ROOT, PROFILE_FILE)
    if not os.path.isfile(prof_path):
        legacy = os.path.join(ROOT, LEGACY_PROFILE_FILE)
        if os.path.isfile(legacy):
            print("note: %s not found, falling back to %s" % (PROFILE_FILE, LEGACY_PROFILE_FILE))
            prof_path = legacy
    if not os.path.isfile(src_path):
        print("error: missing %s" % SOURCES_FILE, file=sys.stderr)
        return 1

    src = parse_min_yaml(read_text(src_path))
    prof = parse_min_yaml(read_text(prof_path)) if os.path.isfile(prof_path) \
        else OrderedDict()

    axis_map = OrderedDict((k.lower(), str(v).strip())
                           for k, v in src.get("axis_map", {}).items())
    refresh_days = int(str(src.get("refresh_interval_days", 7) or 7))
    stale_after = int(str(src.get("stale_after_days", 14) or 14))
    watchlist = [str(x) for x in prof.get("watchlist", [])]
    default_trust = str(prof.get("default_trust", "low"))
    agents = [k for k, v in prof.items()
              if k.startswith("agent_") and isinstance(v, dict)]

    per_model = OrderedDict()
    status = []
    for key, spec in src.items():
        if not (key.startswith("source_") and isinstance(spec, dict)):
            continue
        label = str(spec.get("label", key))
        if offline and str(spec.get("kind", "")).strip() != "local_file":
            status.append({"id": key, "status": "skipped", "label": label,
                           "reason": "offline 模式跳过联网源"})
            continue
        try:
            recs, meta = run_source(key, spec)
            merge_into(per_model, recs, key)
            entry = {"id": key, "status": "ok", "label": label,
                     "kind": str(spec.get("kind", "")), "models": len(recs)}
            entry.update(meta or {})
            status.append(entry)
        except (urllib.error.URLError, urllib.error.HTTPError, OSError, ValueError) as exc:
            status.append({"id": key, "status": "failed", "label": label,
                           "reason": "%s: %s" % (type(exc).__name__, str(exc)[:140])})

    ok_count = sum(1 for s in status if s["status"] == "ok")
    models, unmapped, unmatched, dists = build_catalog(per_model, axis_map, watchlist)

    now = datetime.now(TZ)

    # 防护：本次一个模型都没匹配到（离线模式、或全部源解析失败）时，
    # 不要用空结果覆盖已有目录——那会把之前有效的先验抹掉。
    catalog_path = os.path.join(ROOT, CATALOG_FILE)
    guard_skip = False
    if not check and not models and os.path.isfile(catalog_path):
        if "models: {}" not in read_text(catalog_path):
            guard_skip = True
            print("warn: 本次未匹配到任何模型（离线模式 / 全部源失败 / watchlist 无命中），")
            print("      保留上一次的 %s 不覆盖。确实要覆盖请先删除该文件。" % CATALOG_FILE)

    if not check and not guard_skip:
        text = emit_catalog(now, refresh_days, stale_after, default_trust,
                            status, models, unmapped, unmatched)
        # 仓库约定：入库的文本文件统一 CRLF，避免整文件 diff 翻红
        with open(catalog_path, "wb") as fh:
            fh.write(text.replace("\n", "\r\n").encode("utf-8"))

    if as_json:
        print(json.dumps({
            "generated_at": now.strftime("%Y-%m-%dT%H:%M:%S%z"),
            "catalog_written": not check,
            "sources": status,
            "models_matched": list(models.keys()),
            "models_scored": len(per_model),
            "benchmark_distributions": dict((b, len(v)) for b, v in dists.items()),
            "axis_prior": dict((n, m["axis_prior"]) for n, m in models.items()),
            "unmapped_benchmarks": unmapped,
            "unmatched_patterns": unmatched,
            "agents_declared": agents,
            "default_trust": default_trust,
        }, ensure_ascii=False, indent=2))
        return 0 if ok_count else 1

    print("sources (%d ok / %d total):" % (ok_count, len(status)))
    for st in status:
        extra = []
        if st.get("models") is not None:
            extra.append("%s models" % st["models"])
        if st.get("content_as_of"):
            extra.append("content %s" % st["content_as_of"])
        if st.get("reason"):
            extra.append(st["reason"])
        print("  [%-7s] %-30s %s" % (st["status"], st["label"], " | ".join(extra)))
    print()
    print("scored models on leaderboards: %d" % len(per_model))
    print("watchlist matched: %d / %d" % (len(models), len(watchlist)))
    for name, m in models.items():
        priors = " ".join("%s=%s" % (a, v) for a, v in m["axis_prior"].items())
        print("  %-26s [%s] %s" % (name, m["evidence_grade"], priors))
    if unmatched:
        print("unmatched watchlist patterns (会回退到 default_trust=%s): %s"
              % (default_trust, ", ".join(unmatched)))
    if unmapped:
        top = [(b, n) for b, n in unmapped if n >= UNMAPPED_MIN_MODELS][:8]
        if top:
            print("unmapped benchmarks (有数据但不折算): %s%s"
                  % (", ".join("%s(%d)" % (b, n) for b, n in top),
                     "" if len(top) == len(unmapped) else " …"))
    print()
    if check:
        print("--check: 未写入 %s" % CATALOG_FILE)
    elif guard_skip:
        print("skipped writing %s（见上方 warn）" % CATALOG_FILE)
    else:
        print("wrote %s" % CATALOG_FILE)
    print("note: 榜单只是先验。唯一能提升可信度的是本项目实测（探测 + incidents），")
    print("      见 .ai/project/model-profile.yml 与 .ai/references/model-capability.md 第 7、8 节。")
    return 0 if ok_count else 1


if __name__ == "__main__":
    sys.exit(main())
