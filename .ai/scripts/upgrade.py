#!/usr/bin/env python3
"""安全升级已落地项目的 .ai/ 工作流包 —— 只更新模板区，硬隔离 project/。

用法（在目标项目根执行）：
    python .ai/scripts/upgrade.py /path/to/AIWorkflow        # 模板仓库路径
    python .ai/scripts/upgrade.py <模板路径> --dry-run       # 只看会改什么

设计：路径即规则。模板区（.ai/ 除 project/ 外）整块替换；.ai/project/ 一个字节都不碰。
老项目若 profile 仍在旧位置（.ai/project-profile.yml 等），脚本会迁移到 project/ 后再升级，
迁移前做备份并提供 --no-migrate-legacy 开关。stdlib-only，无第三方依赖。
"""
from __future__ import annotations

import argparse
import filecmp
import hashlib
import shutil
import sys
import tempfile
from pathlib import Path

TEMPLATE_SUBDIR = "project"          # .ai/ 下的隔离目录名
AI_DIR = ".ai"

# 老项目 -> 新位置的迁移映射（镜像结构）
LEGACY_MOVES = {
    "project-profile.yml": "project/project-profile.yml",
    "model-profile.yml": "project/model-profile.yml",
    "model-benchmarks.local.yml": "project/model-benchmarks.local.yml",
    "rules/project-rules.md": "project/rules/project-rules.md",
    "prompts/project.prompt.md": "project/prompts/project.prompt.md",
}
LEGACY_REFS = ["api-contracts", "architecture", "module-map", "key-classes",
               "conventions", "obfuscation", "package-structure",
               "android-kotlin-defaults", "role-first-example"]
for _n in LEGACY_REFS:
    LEGACY_MOVES[f"references/{_n}.md"] = f"project/references/{_n}.md"

# 升级时要跳过的模板区内文件（运行时/本地产物，不来自模板）
TEMPLATE_SKIP = {"bridges-manifest.json"}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def dir_digest(root: Path) -> dict[str, str]:
    return {str(p.relative_to(root)).replace("\\", "/"): sha256(p)
            for p in root.rglob("*") if p.is_file()}


def migrate_legacy(ai_dir: Path, dry_run: bool) -> list[str]:
    """把老项目散落在 .ai/ 里的项目文件迁进 .ai/project/（不覆盖已存在的目标）。"""
    done = []
    for old_rel, new_rel in LEGACY_MOVES.items():
        src = ai_dir / old_rel
        dst = ai_dir / new_rel
        if not src.exists():
            continue
        if dst.exists():
            print(f"warn: both {src.name} and {dst.name} exist; keeping both, manual merge needed")
            continue
        if dry_run:
            done.append(f"move {old_rel} -> {new_rel}")
        else:
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(src), str(dst))
            done.append(f"moved {old_rel} -> {new_rel}")
    return done


def upgrade(target_root: Path, template_root: Path, dry_run: bool,
            no_migrate_legacy: bool) -> int:
    dst_ai = target_root / AI_DIR
    src_ai = template_root / AI_DIR
    if not src_ai.is_dir():
        print(f"error: template .ai/ not found under {template_root}", file=sys.stderr)
        return 1
    if not dst_ai.is_dir():
        print(f"error: target .ai/ not found under {target_root}", file=sys.stderr)
        return 1

    project_dir = dst_ai / TEMPLATE_SUBDIR

    # 先迁移老项目散落的文件，再对 project/ 做快照。
    # 顺序不能反：老项目升级前没有 project/，迁移后才形成完整的隔离区，
    # 若迁移前取快照会得到空集，真实升级后的校验必然误报 digest changed。
    if not no_migrate_legacy:
        moves = migrate_legacy(dst_ai, dry_run)
        for m in moves:
            print(m)

    before = dir_digest(project_dir) if project_dir.is_dir() else {}

    if dry_run:
        # 列出模板区将会被替换/新增的文件
        changes = []
        for src in src_ai.rglob("*"):
            if not src.is_file():
                continue
            rel = src.relative_to(src_ai)
            if rel.parts[0] == TEMPLATE_SUBDIR:
                continue
            if rel.as_posix() in TEMPLATE_SKIP:
                continue
            dst = dst_ai / rel
            if not dst.exists() or not filecmp.cmp(str(src), str(dst), shallow=False):
                changes.append(rel.as_posix())
        print(f"\n[dry-run] {len(changes)} template file(s) would be updated:")
        for c in sorted(changes):
            print("  ", c)
        # dry-run 不真的迁移，统计要加上"散落待迁移"的文件数
        pending = len([m for m in LEGACY_MOVES
                       if (dst_ai / m).exists() and not (dst_ai / LEGACY_MOVES[m]).exists()]) \
            if not no_migrate_legacy else 0
        print(f"[dry-run] {len(before) + pending} project-owned file(s) would be preserved "
              f"({len(before)} already in project/, {pending} to migrate)")
        return 0

    # 真实升级：把 project/ 挪到临时目录，整块替换 .ai/，再挪回来
    with tempfile.TemporaryDirectory(prefix="aiworkflow-upgrade-") as tmp:
        bak = Path(tmp) / TEMPLATE_SUBDIR
        if project_dir.is_dir():
            shutil.move(str(project_dir), str(bak))
        try:
            shutil.rmtree(dst_ai)
            shutil.copytree(src_ai, dst_ai)
        except Exception:
            # 失败回滚：尽量把备份挪回去
            if bak.exists():
                target = dst_ai / TEMPLATE_SUBDIR
                target.parent.mkdir(parents=True, exist_ok=True)
                if target.exists():
                    shutil.rmtree(target)
                shutil.move(str(bak), str(target))
            raise

        restored = dst_ai / TEMPLATE_SUBDIR
        if bak.exists():
            restored.parent.mkdir(parents=True, exist_ok=True)
            if restored.exists():
                shutil.rmtree(restored)
            shutil.move(str(bak), str(restored))

    # 校验 project/ 未被改动
    after = dir_digest(restored) if restored.is_dir() else {}
    if before != after:
        print("error: project/ digest changed during upgrade!", file=sys.stderr)
        for k in sorted(set(before) | set(after)):
            if before.get(k) != after.get(k):
                print(f"  {k}: {before.get(k, 'MISSING')[:12]} -> {after.get(k, 'MISSING')[:12]}",
                      file=sys.stderr)
        return 2

    # 清掉模板带入的旧位置项目文件（若模板仓库自身还留着）
    for old_rel in LEGACY_MOVES:
        stray = dst_ai / old_rel
        if stray.exists():
            stray.unlink()
            print(f"removed legacy stray: {old_rel}")

    print(f"\nupgrade done: {len(before)} project-owned file(s) preserved, "
          f"template区 updated from {template_root}")
    print("next: python .ai/scripts/gen_bridges.py")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("template", help="AIWorkflow 模板仓库根目录（含 .ai/）")
    ap.add_argument("--target", default=".", help="目标项目根目录，默认当前目录")
    ap.add_argument("--dry-run", action="store_true", help="只报告，不改动")
    ap.add_argument("--no-migrate-legacy", action="store_true",
                    help="不自动迁移旧位置的项目文件")
    args = ap.parse_args()
    return upgrade(Path(args.target).resolve(), Path(args.template).resolve(),
                   args.dry_run, args.no_migrate_legacy)


if __name__ == "__main__":
    sys.exit(main())
