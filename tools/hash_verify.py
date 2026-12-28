#!/usr/bin/env python3
"""生成或校验 SHA256 清单。"""
import argparse
import hashlib
import os
from pathlib import Path

CHUNK = 1024 * 1024


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(CHUNK), b""):
            h.update(block)
    return h.hexdigest()


def walk(root: Path, exclude=None):
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d != ".git"]
        for name in filenames:
            p = Path(dirpath) / name
            if exclude is not None and p.resolve() == exclude:
                continue
            yield p, p.relative_to(root).as_posix()


def main():
    ap = argparse.ArgumentParser(description="生成或校验 SHA256 清单")
    ap.add_argument("--root", default=".", help="根目录")
    ap.add_argument("--write", help="写出清单文件路径")
    ap.add_argument("--check", help="按给定清单文件校验")
    args = ap.parse_args()

    root = Path(args.root).expanduser().resolve()
    if not root.is_dir():
        raise SystemExit(f"目录不存在: {root}")
    if not args.write and not args.check:
        raise SystemExit("请指定 --write 或 --check")

    if args.write:
        target = Path(args.write).expanduser().resolve()
        count = 0
        with target.open("w", encoding="utf-8") as f:
            for p, rel in walk(root, exclude=target):
                try:
                    f.write(f"{sha256(p)}  {rel}\n")
                    count += 1
                except OSError:
                    continue
        print(f"已写入 {count} 条记录到 {target}")
        return

    manifest = Path(args.check).expanduser()
    if not manifest.is_file():
        raise SystemExit(f"清单文件不存在: {manifest}")

    missing, changed, ok = [], [], 0
    for line in manifest.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or "  " not in line:
            continue
        expect, rel = line.split("  ", 1)
        p = root / rel
        if not p.is_file():
            missing.append(rel)
            continue
        if sha256(p) != expect:
            changed.append(rel)
        else:
            ok += 1

    print(f"校验通过: {ok}")
    print(f"内容改变: {len(changed)}")
    print(f"文件缺失: {len(missing)}")
    for rel in changed:
        print(f"  [改变] {rel}")
    for rel in missing:
        print(f"  [缺失] {rel}")
    if changed or missing:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
