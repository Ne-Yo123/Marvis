#!/usr/bin/env python3
"""扫描 Markdown 标题并生成目录（只读输出）。"""
import argparse
import re
from pathlib import Path

HEADING = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")


def slug(text: str) -> str:
    s = re.sub(r"[^\w\u4e00-\u9fff\s-]", "", text.lower()).strip()
    return re.sub(r"\s+", "-", s)


def main():
    ap = argparse.ArgumentParser(description="生成 Markdown 目录")
    ap.add_argument("--file", required=True)
    ap.add_argument("--max-level", type=int, default=3)
    ap.add_argument("--write", action="store_true", help="结果追加写回文件末尾")
    args = ap.parse_args()

    path = Path(args.file).expanduser()
    if not path.is_file():
        raise SystemExit(f"文件不存在: {path}")

    lines = path.read_text(encoding="utf-8").splitlines()
    entries = []
    in_fence = False
    for line in lines:
        if line.strip().startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        m = HEADING.match(line)
        if not m:
            continue
        level = len(m.group(1))
        if level > args.max_level:
            continue
        title = m.group(2).strip()
        if not title:
            continue
        entries.append((level, title))

    if not entries:
        print("未找到标题")
        return

    base = min(level for level, _ in entries)
    out = ["## 目录", ""]
    for level, title in entries:
        indent = "  " * (level - base)
        out.append(f"{indent}- [{title}](#{slug(title)})")
    toc = "\n".join(out)

    print(toc)
    if args.write:
        with path.open("a", encoding="utf-8") as f:
            f.write("\n\n" + toc + "\n")
        print(f"\n已追加到 {path}")


if __name__ == "__main__":
    main()
