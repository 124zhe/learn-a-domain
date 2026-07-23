#!/usr/bin/env python3
"""Check that all mandatory learn-a-domain artifacts were actually produced."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--delivery", type=Path, required=True)
    parser.add_argument("--formal-map", type=Path, required=True)
    parser.add_argument("--beautified-map", type=Path, required=True)
    parser.add_argument("--web", type=Path, required=True)
    args = parser.parse_args()
    errors: list[str] = []

    try:
        json.loads(args.delivery.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        errors.append(f"delivery.json 无法读取: {exc}")

    try:
        svg = args.formal_map.read_text(encoding="utf-8")
        if "<svg" not in svg or "<text" not in svg:
            errors.append("正式结构图不是包含文字节点的 SVG")
    except OSError as exc:
        errors.append(f"正式结构图缺失: {exc}")

    if args.beautified_map.suffix.lower() not in {".png", ".jpg", ".jpeg", ".webp"}:
        errors.append("Image2 美化图必须是 PNG、JPEG 或 WebP")
    elif not args.beautified_map.is_file():
        errors.append("Image2 美化图缺失")
    elif args.beautified_map.stat().st_size < 10_000:
        errors.append("Image2 美化图文件异常小，请确认不是占位图或损坏文件")

    try:
        webpage = args.web.read_text(encoding="utf-8")
        if "<html" not in webpage or "__LEARNING_DATA__" in webpage:
            errors.append("单文件网页不完整或仍含模板占位符")
    except OSError as exc:
        errors.append(f"单文件网页缺失: {exc}")

    if errors:
        print(f"FAIL: {len(errors)} 个交付物问题", file=sys.stderr)
        for error in errors:
            print(f"- {error}", file=sys.stderr)
        return 1
    print("PASS: delivery.json、正式 SVG、Image2 美化图和单文件网页均存在。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

