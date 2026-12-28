#!/usr/bin/env python3
"""扫描目录并导出文件清单（只读）。纯标准库实现。"""
import argparse
import csv
import io
import json
import os
from pathlib import Path

SKIP_DIRS = {
    ".git", ".svn", "node_modules", "__pycache__",
    ".ssh", ".aws", ".kube", ".venv", "venv",
}


def scan(root: Path, follow: bool = False):
    rows = []
    for dirpath, dirnames, filenames in os.walk(root, followlinks=follow):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for name in filenames:
            p = Path(dirpath) / name
            try:
                st = p.stat()
            except OSError:
                continue
            rows.append(
                {
                    "path": str(p),
                    "name": p.name,
                    "ext": p.suffix.lower(),
                    "size_bytes": st.st_size,
                    "mtime": int(st.st_mtime),
                }
            )
    return rows


def main():
    ap = argparse.ArgumentParser(description="导出目录文件清单（只读）")
    ap.add_argument("--root", default=".", help="扫描根目录")
    ap.add_argument("--format", choices=["csv", "json"], default="csv")
    ap.add_argument("--out", help="输出文件路径；省略则打印到标准输出")
    ap.add_argument("--follow", action="store_true", help="跟随符号链接")
    args = ap.parse_args()

    root = Path(args.root).expanduser().resolve()
    if not root.is_dir():
        raise SystemExit(f"目录不存在: {root}")

    rows = scan(root, args.follow)
    rows.sort(key=lambda r: r["path"])

    if args.format == "json":
        text = json.dumps(rows, ensure_ascii=False, indent=2)
    else:
        buf = io.StringIO()
        writer = csv.DictWriter(
            buf, fieldnames=["path", "name", "ext", "size_bytes", "mtime"]
        )
        writer.writeheader()
        writer.writerows(rows)
        text = buf.getvalue()

    if args.out:
        Path(args.out).write_text(text, encoding="utf-8")
        print(f"已写入 {args.out}，共 {len(rows)} 个文件")
    else:
        print(text)


if __name__ == "__main__":
    main()
