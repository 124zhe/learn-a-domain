#!/usr/bin/env python3
"""Validate a learn-a-domain delivery JSON file."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from urllib.parse import urlparse


REQUIRED_PROFILE = (
    "purpose",
    "outcome",
    "background",
    "time_budget",
    "existing_materials",
    "preference",
)
REQUIRED_TOPIC = (
    "id",
    "title",
    "definition",
    "plain_explanation",
    "why",
    "relations",
    "misconceptions",
    "self_check",
    "resource_ids",
    "details",
)
REQUIRED_PROJECT = (
    "order",
    "title",
    "goal",
    "prerequisites",
    "skills",
    "tasks",
    "deliverables",
    "criteria",
    "resource_ids",
)
REQUIRED_EXAM = (
    "core_rules",
    "prerequisites",
    "question_forms",
    "focus_and_difficulty",
    "question",
    "solution_steps",
    "common_errors",
    "review_order",
    "resource_ids",
    "importance",
)
REQUIRED_RESOURCE = (
    "id",
    "title",
    "type",
    "stage",
    "time",
    "why",
    "language",
    "url",
    "authority",
    "verified_on",
)


def nonempty(value: object) -> bool:
    if isinstance(value, str):
        return bool(value.strip())
    if isinstance(value, (list, dict)):
        return bool(value)
    return value is not None


def require_fields(obj: dict, fields: tuple[str, ...], path: str, errors: list[str]) -> None:
    for field in fields:
        if field not in obj or not nonempty(obj[field]):
            errors.append(f"{path}.{field} 缺失或为空")


def validate(data: dict) -> list[str]:
    errors: list[str] = []
    for field in ("domain", "title", "mode", "profile", "one_sentence", "why_learn", "modules", "resources", "quick_route"):
        if field not in data or not nonempty(data[field]):
            errors.append(f"顶层字段 {field} 缺失或为空")

    mode = data.get("mode")
    if mode not in {"quick", "project", "exam"}:
        errors.append("mode 必须是 quick、project 或 exam")

    profile = data.get("profile", {})
    if isinstance(profile, dict):
        require_fields(profile, REQUIRED_PROFILE, "profile", errors)
    else:
        errors.append("profile 必须是对象")

    resources = data.get("resources", [])
    resource_by_id: dict[str, dict] = {}
    for index, resource in enumerate(resources if isinstance(resources, list) else []):
        path = f"resources[{index}]"
        if not isinstance(resource, dict):
            errors.append(f"{path} 必须是对象")
            continue
        require_fields(resource, REQUIRED_RESOURCE, path, errors)
        resource_id = resource.get("id")
        if resource_id in resource_by_id:
            errors.append(f"资料 id 重复: {resource_id}")
        elif resource_id:
            resource_by_id[resource_id] = resource
        url = resource.get("url", "")
        parsed = urlparse(url)
        if parsed.scheme != "https" or not parsed.netloc:
            errors.append(f"{path}.url 必须是可直达的 HTTPS URL")

    modules = data.get("modules", [])
    if not isinstance(modules, list):
        errors.append("modules 必须是数组")
        modules = []
    if len(modules) > 8:
        errors.append("第一层模块不能超过 8 个")
    if len(modules) == 0:
        errors.append("至少需要一个模块")

    seen_module_ids: set[str] = set()
    seen_topic_ids: set[str] = set()
    for module_index, module in enumerate(modules):
        path = f"modules[{module_index}]"
        if not isinstance(module, dict):
            errors.append(f"{path} 必须是对象")
            continue
        require_fields(module, ("id", "title", "summary", "why", "order", "topics", "system_resource_ids"), path, errors)
        module_id = module.get("id")
        if module_id in seen_module_ids:
            errors.append(f"模块 id 重复: {module_id}")
        elif module_id:
            seen_module_ids.add(module_id)
        topics = module.get("topics", [])
        if not isinstance(topics, list):
            errors.append(f"{path}.topics 必须是数组")
            continue
        if len(topics) > 4:
            errors.append(f"{path} 第一层知识点不能超过 4 个")
        if len(topics) == 0:
            errors.append(f"{path} 至少需要一个知识点")
        validate_resource_ids(module.get("system_resource_ids", []), resource_by_id, f"{path}.system_resource_ids", errors)

        for topic_index, topic in enumerate(topics):
            topic_path = f"{path}.topics[{topic_index}]"
            if not isinstance(topic, dict):
                errors.append(f"{topic_path} 必须是对象")
                continue
            require_fields(topic, REQUIRED_TOPIC, topic_path, errors)
            topic_id = topic.get("id")
            if topic_id in seen_topic_ids:
                errors.append(f"知识点 id 重复: {topic_id}")
            elif topic_id:
                seen_topic_ids.add(topic_id)
            ids = topic.get("resource_ids", [])
            validate_resource_ids(ids, resource_by_id, f"{topic_path}.resource_ids", errors)
            linked = [resource_by_id[item] for item in ids if item in resource_by_id]
            if linked and not any(resource.get("language") == "中文" for resource in linked):
                errors.append(f"{topic_path} 缺少中文快速资料")
            if mode == "exam":
                exam = topic.get("exam")
                if not isinstance(exam, dict):
                    errors.append(f"{topic_path}.exam 在考试模式下必须存在")
                else:
                    require_fields(exam, REQUIRED_EXAM, f"{topic_path}.exam", errors)
                    validate_resource_ids(exam.get("resource_ids", []), resource_by_id, f"{topic_path}.exam.resource_ids", errors)
                    question = exam.get("question", {})
                    if isinstance(question, dict):
                        kind = question.get("kind")
                        if kind not in {"用户提供真题", "官方真题", "官方样题", "原创模拟题"}:
                            errors.append(f"{topic_path}.exam.question.kind 标注不合法")

    quick_route = data.get("quick_route", [])
    if isinstance(quick_route, list):
        for index, step in enumerate(quick_route):
            if not isinstance(step, dict):
                errors.append(f"quick_route[{index}] 必须是对象")
                continue
            require_fields(step, ("order", "title", "goal", "module_ids", "check_question"), f"quick_route[{index}]", errors)
            for module_id in step.get("module_ids", []):
                if module_id not in seen_module_ids:
                    errors.append(f"quick_route[{index}] 引用了不存在的模块 {module_id}")

    if mode == "project":
        project_route = data.get("project_route", [])
        if not isinstance(project_route, list) or not project_route:
            errors.append("项目模式必须包含 project_route")
        else:
            for index, stage in enumerate(project_route):
                if not isinstance(stage, dict):
                    errors.append(f"project_route[{index}] 必须是对象")
                    continue
                require_fields(stage, REQUIRED_PROJECT, f"project_route[{index}]", errors)
                validate_resource_ids(stage.get("resource_ids", []), resource_by_id, f"project_route[{index}].resource_ids", errors)

    if not isinstance(data.get("risk_notes", []), list):
        errors.append("risk_notes 必须是数组")
    if not isinstance(data.get("not_now", []), list):
        errors.append("not_now 必须是数组")
    return errors


def validate_resource_ids(ids: object, resource_by_id: dict[str, dict], path: str, errors: list[str]) -> None:
    if not isinstance(ids, list) or not ids:
        errors.append(f"{path} 至少需要一个资料 id")
        return
    for resource_id in ids:
        if resource_id not in resource_by_id:
            errors.append(f"{path} 引用了不存在的资料 {resource_id}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("delivery", type=Path)
    args = parser.parse_args()
    try:
        data = json.loads(args.delivery.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"FAIL: 无法读取 JSON: {exc}", file=sys.stderr)
        return 2
    errors = validate(data)
    if errors:
        print(f"FAIL: {len(errors)} 个问题", file=sys.stderr)
        for error in errors:
            print(f"- {error}", file=sys.stderr)
        return 1
    topic_count = sum(len(module["topics"]) for module in data["modules"])
    print(f"PASS: {len(data['modules'])} 个模块，{topic_count} 个知识点，{len(data['resources'])} 条资料。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

