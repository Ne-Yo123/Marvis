#!/usr/bin/env python3
"""CSV 与 JSON 互转。"""
import argparse
import csv
import json
import sys
from pathlib import Path


def csv_to_json(src: Path, dst: Path) -> int:
    with src.open("r", encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    dst.write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
    return len(rows)


def json_to_csv(src: Path, dst: Path) -> int:
    raw = json.loads(src.read_text(encoding="utf-8"))
    data = [raw] if isinstance(raw, dict) else raw
    if not isinstance(data, list):
        sys.exit("JSON 顶层需为对象或对象数组")
    if len(data) == 0:
        sys.exit("JSON 内容为空，无法转换")

    fieldnames = []
    for row in data:
        if not isinstance(row, dict):
            sys.exit("JSON 数组内需全为对象")
        for key in row:
            if key not in fieldnames:
                fieldnames.append(key)

    with dst.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for row in data:
            writer.writerow({key: row.get(key, "") for key in fieldnames})
    return len(data)


def main():
    ap = argparse.ArgumentParser(description="CSV / JSON 互转")
    ap.add_argument("--input", required=True, help="输入文件")
    ap.add_argument("--output", help="输出文件，默认与输入同名换扩展名")
    ap.add_argument("--to", choices=["json", "csv"], help="目标格式，默认按输入推断")
    args = ap.parse_args()

    src = Path(args.input).expanduser()
    if not src.is_file():
        sys.exit(f"文件不存在: {src}")

    to = args.to or ("json" if src.suffix.lower() == ".csv" else "csv")
    dst = Path(args.output).expanduser() if args.output else src.with_suffix("." + to)
    if dst.resolve() == src.resolve():
        sys.exit("输出路径与输入相同，已中止")

    count = csv_to_json(src, dst) if to == "json" else json_to_csv(src, dst)
    print(f"已转换 {count} 条记录: {src} -> {dst}")


if __name__ == "__main__":
    main()
