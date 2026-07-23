# Delivery JSON 数据结构

使用 UTF-8 JSON。顶层字段：

```json
{
  "domain": "领域名称",
  "title": "页面标题",
  "mode": "quick | project | exam",
  "profile": {
    "purpose": "学习目的",
    "outcome": "最终效果",
    "background": "当前基础",
    "time_budget": "可投入时间",
    "existing_materials": "已有资料或无",
    "preference": "学习偏好"
  },
  "one_sentence": "一句话解释领域",
  "why_learn": "为什么值得了解",
  "modules": [],
  "resources": [],
  "quick_route": [],
  "project_route": [],
  "risk_notes": [],
  "not_now": []
}
```

## module

```json
{
  "id": "stable-id",
  "title": "模块名称",
  "summary": "模块作用",
  "why": "为什么学习本模块",
  "order": 1,
  "topic_ids": ["topic-id"],
  "topics": [],
  "system_resource_ids": ["resource-id"]
}
```

模块最多 8 个，`topics` 最多 4 个第一层知识点。深入内容写进 topic 的 `details`，不要继续增加第一层同级节点。

## topic

```json
{
  "id": "topic-id",
  "title": "知识点",
  "definition": "一句话定义",
  "plain_explanation": "通俗解释",
  "why": "为什么学",
  "relations": ["关系说明"],
  "misconceptions": ["常见误解"],
  "self_check": "理解检查问题",
  "resource_ids": ["resource-id"],
  "details": ["第二层子知识点"],
  "exam": null
}
```

考试模式把十项考点内容写进 `exam` 对象；其他模式为 `null` 或省略。

## resource

```json
{
  "id": "resource-id",
  "title": "资料标题",
  "type": "文章 | 博客 | B站视频 | 书籍 | 官方文档 | 真题",
  "stage": "快速理解 | 系统学习 | 深入核验",
  "time": "预计耗时",
  "why": "推荐理由",
  "language": "中文",
  "url": "https://...",
  "authority": "可信度说明",
  "verified_on": "YYYY-MM-DD"
}
```

## project_route

项目模式中每项必须包含：`order`、`title`、`goal`、`prerequisites`、`skills`、`tasks`、`deliverables`、`criteria`、`resource_ids`。

## quick_route

每项包含：`order`、`title`、`goal`、`module_ids`、`check_question`。

