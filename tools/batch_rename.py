#!/usr/bin/env python3
"""批量重命名（默认 dry-run 演练，加 --apply 才真正执行）。"""
import argparse
import re
from pathlib import Path


def build_name(name: str, stem_fn) -> str:
    head, sep, tail = name.rpartition(".")
    if sep:
        stem, ext = head, "." + tail
    else:
        stem, ext = name, ""
    return stem_fn(stem) + ext


def main():
    ap = argparse.ArgumentParser(description="批量重命名，默认演练不执行")
    ap.add_argument("--root", default=".", help="目标目录")
    ap.add_argument("--prefix", default="", help="文件名前缀")
    ap.add_argument("--suffix", default="", help="文件名后缀（加在扩展名前）")
    ap.add_argument("--pattern", help="要替换的正则")
    ap.add_argument("--replace", default="", help="替换成的文本")
    ap.add_argument("--apply", action="store_true", help="真正执行重命名")
    args = ap.parse_args()

    root = Path(args.root).expanduser().resolve()
    if not root.is_dir():
        raise SystemExit(f"目录不存在: {root}")
    if not (args.prefix or args.suffix or args.pattern):
        raise SystemExit("至少指定 --prefix / --suffix / --pattern 之一")

    regex = re.compile(args.pattern) if args.pattern else None

    def transform(stem: str) -> str:
        if regex is not None:
            stem = regex.sub(args.replace, stem)
        return f"{args.prefix}{stem}{args.suffix}"

    plan = []
    for p in sorted(root.iterdir()):
        if not p.is_file():
            continue
        new_name = build_name(p.name, transform)
        if new_name != p.name:
            plan.append((p, p.with_name(new_name)))

    if not plan:
        print("没有需要改名的文件")
        return

    conflicts = [dst for _src, dst in plan if dst.exists()]
    for src, dst in plan:
        flag = "冲突" if dst.exists() else "OK"
        print(f"[{flag}] {src.name} -> {dst.name}")
    print(f"\n共 {len(plan)} 项，冲突 {len(conflicts)} 项")

    if not args.apply:
        print("演练模式，未改动任何文件。确认无误后加 --apply 执行。")
        return
    if conflicts:
        raise SystemExit("存在目标文件同名冲突，已中止。请调整规则后重试。")

    for src, dst in plan:
        src.rename(dst)
    print(f"已重命名 {len(plan)} 个文件")


if __name__ == "__main__":
    main()
