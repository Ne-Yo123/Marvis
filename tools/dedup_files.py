#!/usr/bin/env python3
"""按大小 + SHA256 查找完全重复的文件（默认仅报告，不删除）。"""
import argparse
import hashlib
import os
import shutil
from collections import defaultdict
from pathlib import Path

CHUNK = 1024 * 1024


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(CHUNK), b""):
            h.update(block)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser(description="查找重复文件（默认只报告）")
    ap.add_argument("--root", default=".", help="扫描根目录")
    ap.add_argument("--min-size", type=int, default=1, help="最小文件字节数，默认 1")
    ap.add_argument("--move-to", help="把多余副本移动到该隔离目录（不删除）")
    args = ap.parse_args()

    root = Path(args.root).expanduser().resolve()
    if not root.is_dir():
        raise SystemExit(f"目录不存在: {root}")

    by_size = defaultdict(list)
    for dirpath, _dirnames, filenames in os.walk(root):
        for name in filenames:
            p = Path(dirpath) / name
            try:
                size = p.stat().st_size
            except OSError:
                continue
            if size >= args.min_size:
                by_size[size].append(p)

    groups = []
    for size, paths in by_size.items():
        if len(paths) < 2:
            continue
        by_hash = defaultdict(list)
        for p in paths:
            try:
                by_hash[sha256(p)].append(p)
            except OSError:
                continue
        for digest, same in by_hash.items():
            if len(same) > 1:
                groups.append((digest, size, sorted(same)))

    if not groups:
        print("未发现重复文件")
        return

    wasted = 0
    for digest, size, same in groups:
        wasted += size * (len(same) - 1)
        print(f"\n[{digest[:12]}] {size} 字节 x {len(same)}")
        for p in same:
            print(f"  {p}")

    print(f"\n共 {len(groups)} 组重复，可释放 {wasted} 字节")

    if args.move_to:
        target = Path(args.move_to).expanduser().resolve()
        target.mkdir(parents=True, exist_ok=True)
        moved = 0
        for digest, _size, same in groups:
            for p in same[1:]:
                dest = target / f"{digest[:8]}_{p.name}"
                n = 1
                while dest.exists():
                    dest = target / f"{digest[:8]}_{n}_{p.name}"
                    n += 1
                shutil.move(str(p), str(dest))
                moved += 1
        print(f"已移动 {moved} 个副本到 {target}")


if __name__ == "__main__":
    main()
