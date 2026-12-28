#!/usr/bin/env python3
"""文本统计：行数、字数、字符数、高频词（只读）。"""
import argparse
import re
from collections import Counter
from pathlib import Path

TOKEN = re.compile(r"[\w\u4e00-\u9fff]+", re.UNICODE)


def main():
    ap = argparse.ArgumentParser(description="文本统计（只读）")
    ap.add_argument("--file", required=True, help="目标文本文件")
    ap.add_argument("--top", type=int, default=10, help="输出前 N 个高频词")
    ap.add_argument("--min-len", type=int, default=2, help="词最小长度")
    args = ap.parse_args()

    path = Path(args.file).expanduser()
    if not path.is_file():
        raise SystemExit(f"文件不存在: {path}")

    text = path.read_text(encoding="utf-8", errors="replace")
    lines = text.splitlines()
    tokens = [t.lower() for t in TOKEN.findall(text) if len(t) >= args.min_len]

    print(f"文件: {path}")
    print(f"行数: {len(lines)}")
    print(f"非空行: {sum(1 for line in lines if line.strip())}")
    print(f"字符数: {len(text)}")
    print(f"词元数: {len(tokens)}")

    if args.top > 0 and tokens:
        print(f"\n高频词 Top {args.top}:")
        for word, count in Counter(tokens).most_common(args.top):
            print(f"  {count:>6}  {word}")


if __name__ == "__main__":
    main()
