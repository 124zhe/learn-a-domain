#!/usr/bin/env python3
"""Render an accurate SVG knowledge map from delivery JSON."""

from __future__ import annotations

import argparse
import html
import json
from pathlib import Path


COLORS = ["#16877f", "#de654f", "#bd8114", "#3d78ba", "#7b5bb3", "#568b4c", "#b4567d", "#4d8290"]
TINTS = ["#e5f3f1", "#fbe9e5", "#fff3d8", "#e8f1fb", "#f0eafa", "#eaf3e7", "#f7e9ef", "#e8f1f3"]


def esc(value: object) -> str:
    return html.escape(str(value), quote=True)


def shorten(value: str, limit: int) -> str:
    return value if len(value) <= limit else value[: limit - 1] + "…"


def text(
    x: float,
    y: float,
    value: str,
    size: int,
    weight: int = 400,
    fill: str = "#17222d",
    anchor: str = "start",
) -> str:
    return (
        f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" font-weight="{weight}" '
        f'fill="{fill}" text-anchor="{anchor}" '
        'font-family="Microsoft YaHei, PingFang SC, sans-serif">'
        f"{esc(value)}</text>"
    )


def rounded_rect(
    x: float,
    y: float,
    width: float,
    height: float,
    fill: str,
    stroke: str,
    radius: int = 8,
    stroke_width: int = 2,
) -> str:
    return (
        f'<rect x="{x:.1f}" y="{y:.1f}" width="{width:.1f}" height="{height:.1f}" '
        f'rx="{radius}" fill="{fill}" stroke="{stroke}" stroke-width="{stroke_width}"/>'
    )


def branch_path(x1: float, y1: float, x2: float, y2: float, color: str, width: int) -> str:
    direction = 1 if x2 > x1 else -1
    bend = max(70, abs(x2 - x1) * 0.52)
    c1 = x1 + direction * bend
    c2 = x2 - direction * bend
    return (
        f'<path d="M{x1:.1f},{y1:.1f} C{c1:.1f},{y1:.1f} {c2:.1f},{y2:.1f} '
        f'{x2:.1f},{y2:.1f}" fill="none" stroke="{color}" stroke-width="{width}" '
        'stroke-linecap="round"/>'
    )


def render_mindmap(data: dict) -> tuple[str, int, int]:
    modules = sorted(data["modules"], key=lambda item: item.get("order", 0))
    width = 1800
    split = (len(modules) + 1) // 2
    left_modules = modules[:split]
    right_modules = modules[split:]
    max_side = max(len(left_modules), len(right_modules), 1)
    height = max(1000, max_side * 285 + 150)
    center_x, center_y = width / 2, height / 2
    center_w, center_h = 250, 94
    module_w, module_h = 260, 66
    topic_w, topic_h = 330, 44
    left_module_x = 470
    right_module_x = width - left_module_x - module_w
    left_topic_x = 45
    right_topic_x = width - left_topic_x - topic_w

    parts: list[str] = [
        f'<rect width="{width}" height="{height}" fill="#ffffff"/>',
        text(60, 64, data["title"], 32, 800),
        text(60, 101, shorten(data["one_sentence"], 82), 16, 400, "#687682"),
        text(width - 60, 66, "粗线：一级模块　细线：具体知识点", 13, 600, "#73818b", "end"),
    ]

    positions: dict[str, tuple[float, float, str]] = {}

    def render_side(side_modules: list[dict], side: str, source_offset: int) -> None:
        if not side_modules:
            return
        usable_top, usable_bottom = 145, height - 105
        slot = (usable_bottom - usable_top) / len(side_modules)
        for local_index, module in enumerate(side_modules):
            global_index = source_offset + local_index
            color = COLORS[global_index % len(COLORS)]
            tint = TINTS[global_index % len(TINTS)]
            cy = usable_top + slot * (local_index + 0.5)
            module_x = left_module_x if side == "left" else right_module_x
            module_edge = module_x + module_w if side == "left" else module_x
            center_edge = center_x - center_w / 2 if side == "left" else center_x + center_w / 2
            parts.append(branch_path(center_edge, center_y, module_edge, cy, color, 8))
            positions[module["id"]] = (module_x, cy, side)

            topic_count = len(module["topics"])
            topic_spacing = min(62, max(48, slot / max(topic_count, 1)))
            first_topic_y = cy - (topic_count - 1) * topic_spacing / 2
            topic_x = left_topic_x if side == "left" else right_topic_x
            topic_edge = topic_x + topic_w if side == "left" else topic_x

            for topic_index, topic in enumerate(module["topics"]):
                topic_y = first_topic_y + topic_index * topic_spacing
                parts.append(branch_path(module_edge, cy, topic_edge, topic_y, color, 3))
                parts.append(
                    f'<circle cx="{topic_edge:.1f}" cy="{topic_y:.1f}" r="4.5" fill="{color}"/>'
                )
                if side == "left":
                    parts.append(
                        f'<line x1="{topic_x + 18:.1f}" y1="{topic_y + 17:.1f}" '
                        f'x2="{topic_x + topic_w:.1f}" y2="{topic_y + 17:.1f}" '
                        f'stroke="{color}" stroke-width="2"/>'
                    )
                    parts.append(text(topic_x + topic_w - 10, topic_y + 7, shorten(topic["title"], 24), 16, 600, "#26333d", "end"))
                else:
                    parts.append(
                        f'<line x1="{topic_x:.1f}" y1="{topic_y + 17:.1f}" '
                        f'x2="{topic_x + topic_w - 18:.1f}" y2="{topic_y + 17:.1f}" '
                        f'stroke="{color}" stroke-width="2"/>'
                    )
                    parts.append(text(topic_x + 10, topic_y + 7, shorten(topic["title"], 24), 16, 600, "#26333d"))

            parts.append(rounded_rect(module_x, cy - module_h / 2, module_w, module_h, tint, color, 7, 2))
            badge_x = module_x + 28 if side == "right" else module_x + module_w - 28
            parts.append(f'<circle cx="{badge_x:.1f}" cy="{cy:.1f}" r="18" fill="{color}"/>')
            parts.append(text(badge_x, cy + 6, str(global_index + 1), 15, 800, "#ffffff", "middle"))
            label_x = module_x + 56 if side == "right" else module_x + module_w - 56
            anchor = "start" if side == "right" else "end"
            parts.append(text(label_x, cy + 7, shorten(module["title"], 16), 20, 800, "#26333d", anchor))

    render_side(left_modules, "left", 0)
    render_side(right_modules, "right", split)

    parts.append(rounded_rect(center_x - center_w / 2, center_y - center_h / 2, center_w, center_h, "#e3f1f2", "#2e9190", 8, 3))
    parts.append(text(center_x, center_y - 3, data["domain"], 27, 850, "#1d3f43", "middle"))
    mode_label = {"quick": "快速认知", "project": "项目成果", "exam": "考试证书"}.get(data["mode"], "知识地图")
    parts.append(text(center_x, center_y + 26, f"{mode_label} · 点击网页节点查看解释与资料", 12, 600, "#557176", "middle"))

    if data.get("mode") == "quick":
        sequence = "学习主线：先分边界 → 认符号 → 看排盘 → 懂解读 → 查证据"
        parts.append(rounded_rect(center_x - 265, height - 60, 530, 34, "#f4f7f8", "#d7e0e4", 17, 1))
        parts.append(text(center_x, height - 38, sequence, 13, 700, "#5d6c76", "middle"))

    return "".join(parts), width, height


def render_project(data: dict) -> tuple[str, int, int]:
    stages = sorted(data.get("project_route", []), key=lambda item: item.get("order", 0))
    width, height = 1800, max(820, len(stages) * 220 + 250)
    parts = [f'<rect width="{width}" height="{height}" fill="#ffffff"/>']
    parts.append(text(70, 72, data["title"], 34, 800))
    parts.append(text(70, 111, "最终成果位于中心，阶段、任务和技能向外展开", 16, 400, "#677680"))
    center_x, center_y = width / 2, height / 2
    parts.append(rounded_rect(center_x - 170, center_y - 54, 340, 108, "#e3f1f2", "#2e9190", 8, 3))
    parts.append(text(center_x, center_y - 6, "最终成果", 16, 700, "#4e6e72", "middle"))
    parts.append(text(center_x, center_y + 27, shorten(data["profile"]["outcome"], 24), 22, 850, "#1d3f43", "middle"))
    for index, stage in enumerate(stages):
        side = "left" if index % 2 == 0 else "right"
        row = index // 2
        count_on_side = (len(stages) + (1 if side == "left" else 0)) // 2
        spacing = (height - 220) / max(count_on_side, 1)
        y = 150 + spacing * (row + 0.5)
        color = COLORS[index % len(COLORS)]
        tint = TINTS[index % len(TINTS)]
        box_w, box_h = 520, 150
        x = 80 if side == "left" else width - 80 - box_w
        box_edge = x + box_w if side == "left" else x
        center_edge = center_x - 170 if side == "left" else center_x + 170
        parts.append(branch_path(center_edge, center_y, box_edge, y, color, 7))
        parts.append(rounded_rect(x, y - box_h / 2, box_w, box_h, tint, color, 8, 2))
        parts.append(text(x + 26, y - 34, f"阶段 {index + 1} · {stage['title']}", 20, 850, "#26333d"))
        parts.append(text(x + 26, y - 3, shorten(stage["goal"], 42), 14, 500, "#53636e"))
        skills = "、".join(stage.get("skills", [])[:4])
        tasks = "；".join(stage.get("tasks", [])[:2])
        parts.append(text(x + 26, y + 28, f"技能：{shorten(skills, 40)}", 13, 600, "#53636e"))
        parts.append(text(x + 26, y + 55, f"任务：{shorten(tasks, 40)}", 13, 600, "#53636e"))
    return "".join(parts), width, height


def render(data: dict) -> str:
    body, width, height = render_project(data) if data.get("mode") == "project" else render_mindmap(data)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}">{body}</svg>'
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("delivery", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    data = json.loads(args.delivery.read_text(encoding="utf-8"))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(render(data), encoding="utf-8")
    print(f"WROTE: {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
