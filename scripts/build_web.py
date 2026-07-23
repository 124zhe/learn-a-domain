#!/usr/bin/env python3
"""Build a standalone learning-map webpage from delivery JSON."""

from __future__ import annotations

import argparse
import json
from datetime import date
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("delivery", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--template", type=Path)
    args = parser.parse_args()

    data = json.loads(args.delivery.read_text(encoding="utf-8"))
    default_template = Path(__file__).resolve().parent.parent / "assets" / "web-template.html"
    template_path = args.template or default_template
    template = template_path.read_text(encoding="utf-8")
    safe_json = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    html = template.replace("__LEARNING_DATA__", safe_json).replace("__GENERATED_ON__", date.today().isoformat())
    if "__LEARNING_DATA__" in html:
        raise ValueError("网页模板的数据占位符替换失败")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(html, encoding="utf-8")
    print(f"WROTE: {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

