#!/usr/bin/env python3
"""Smoke-test validators and generators for all three modes."""

from __future__ import annotations

import copy
import json
import os
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"


def base_delivery(mode: str) -> dict:
    topic = {
        "id": "core-concept",
        "title": "核心概念",
        "definition": "理解该领域必须先掌握的基础概念。",
        "plain_explanation": "它提供后续知识共同使用的语言和判断基础。",
        "why": "没有这层基础，容易记住名词却无法理解关系。",
        "relations": ["它是后续方法的前置知识"],
        "misconceptions": ["把概念名称当作已经理解"],
        "self_check": "你能否不用原句解释这个概念？",
        "resource_ids": ["intro"],
        "details": ["子概念 A", "子概念 B"],
    }
    if mode == "exam":
        topic["exam"] = {
            "core_rules": ["规则 A"],
            "prerequisites": ["前置 A"],
            "question_forms": ["选择题"],
            "focus_and_difficulty": "重点是理解条件，难点是识别边界。",
            "question": {"kind": "原创模拟题", "text": "示例题目", "source": "本 Skill 原创", "year": ""},
            "solution_steps": ["第一步识别条件", "第二步应用规则"],
            "common_errors": ["忽略适用条件"],
            "review_order": "先规则，再题型，最后复盘。",
            "resource_ids": ["intro"],
            "importance": "考纲要求；常考程度暂无可靠统计。",
        }
    data = {
        "domain": "测试领域",
        "title": "测试领域快速入门",
        "mode": mode,
        "profile": {
            "purpose": "建立认知",
            "outcome": "能解释领域结构",
            "background": "完全零基础",
            "time_budget": "45 分钟",
            "existing_materials": "无",
            "preference": "中文文章和 B 站视频",
        },
        "one_sentence": "这是用于验证 Skill 工具链的测试领域。",
        "why_learn": "验证同一份结构化数据可以生成知识图和网页。",
        "modules": [{
            "id": "foundation",
            "title": "基础模块",
            "summary": "先建立共同语言",
            "why": "为后续学习提供前置基础",
            "order": 1,
            "topic_ids": ["core-concept"],
            "topics": [topic],
            "system_resource_ids": ["intro"],
        }],
        "resources": [{
            "id": "intro",
            "title": "中文入门资料",
            "type": "文章",
            "stage": "快速理解",
            "time": "10 分钟",
            "why": "用于验证资源卡",
            "language": "中文",
            "url": "https://example.com/intro",
            "authority": "测试资料",
            "verified_on": "2026-07-22",
        }],
        "quick_route": [{
            "order": 1,
            "title": "先看基础",
            "goal": "理解核心概念",
            "module_ids": ["foundation"],
            "check_question": "能否解释核心概念？",
        }],
        "project_route": [],
        "risk_notes": ["这是测试数据，不用于现实决策。"],
        "not_now": ["高级内容"],
    }
    if mode == "project":
        data["project_route"] = [{
            "order": 1,
            "title": "完成最小成果",
            "goal": "建立可验收闭环",
            "prerequisites": ["核心概念"],
            "skills": ["技能 A"],
            "tasks": ["执行任务 A"],
            "deliverables": ["成果 A"],
            "criteria": ["成果可以被检查"],
            "resource_ids": ["intro"],
        }]
    return data


def run(*args: str, expected: int = 0) -> subprocess.CompletedProcess[str]:
    env = os.environ.copy()
    env["PYTHONUTF8"] = "1"
    result = subprocess.run(
        [sys.executable, *args],
        text=True,
        capture_output=True,
        encoding="utf-8",
        errors="replace",
        env=env,
    )
    if result.returncode != expected:
        raise AssertionError(f"命令失败: {args}\nSTDOUT:\n{result.stdout}\nSTDERR:\n{result.stderr}")
    return result


def main() -> int:
    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        for mode in ("quick", "project", "exam"):
            delivery = tmp_path / f"{mode}.json"
            svg = tmp_path / f"{mode}.svg"
            webpage = tmp_path / f"{mode}.html"
            delivery.write_text(json.dumps(base_delivery(mode), ensure_ascii=False, indent=2), encoding="utf-8")
            run(str(SCRIPTS / "validate_delivery.py"), str(delivery))
            run(str(SCRIPTS / "render_formal_map.py"), str(delivery), "--output", str(svg))
            run(str(SCRIPTS / "build_web.py"), str(delivery), "--output", str(webpage))
            assert svg.read_text(encoding="utf-8").startswith("<svg")
            root = ET.parse(svg).getroot()
            assert root.tag.endswith("svg")
            assert any("测试领域快速入门" in (node.text or "") for node in root.iter())
            html = webpage.read_text(encoding="utf-8")
            assert "__LEARNING_DATA__" not in html
            assert "测试领域快速入门" in html
            assert "data-view=\"map\"" in html
            assert "mindmap-viewport" in html
            assert "mm-module-node" in html

        invalid = base_delivery("quick")
        invalid["modules"] = [copy.deepcopy(invalid["modules"][0]) for _ in range(9)]
        for index, module in enumerate(invalid["modules"]):
            module["id"] = f"module-{index}"
            module["topics"][0]["id"] = f"topic-{index}"
        invalid_path = tmp_path / "invalid.json"
        invalid_path.write_text(json.dumps(invalid, ensure_ascii=False), encoding="utf-8")
        result = run(str(SCRIPTS / "validate_delivery.py"), str(invalid_path), expected=1)
        assert "不能超过 8 个" in result.stderr
    print("PASS: quick、project、exam 三种模式的校验、SVG 和网页生成均正常。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
