# 陌生领域快速入门

`learn-a-domain` 是一个面向完全新手的 Codex Skill。它不会直接堆砌概念和资料，而是先确认学习目的、预期成果、当前基础和时间预算，再生成一份清晰的知识地图与可执行学习路线。

## 当前版本

- 归档版本：`v0.1.0`
- 归档日期：2026-07-23
- 状态：当前稳定快照，保留后续改版前的放射式思维导图方案

## 能做什么

- 先询问学习目的、最终成果、基础、时间和资料偏好
- 支持快速认知、项目成果、考试证书三种模式
- 生成“中心主题 -> 一级模块 -> 具体知识点”的放射式思维导图
- 为知识点补充定义、通俗解释、学习原因、常见误区和理解检查
- 优先推荐中文文章、博客和免费 B 站视频，并提供直达链接
- 生成正式知识图、Image2 美化图和可交互的本地网页
- 对交付数据、图片和网页进行自动检查

## 使用方式

在 Codex 中安装该 Skill 后，可以直接说：

```text
使用 learn-a-domain，我想学习心理学。
```

Skill 会先收集必要信息并判断模式。用户确认模式后，才会联网研究并生成完整交付物。

也可以直接提供较完整的需求：

```text
使用 learn-a-domain，我想学习 AI Agent。
目标是能写代码做一个简单 Demo；我会 Python 基础语法；
每天可以投入 2 小时，希望 1 个月完成；优先中文文章和 B 站视频。
```

## 三种模式

| 模式 | 适用场景 | 核心交付 |
|---|---|---|
| 快速认知 `quick` | 想在 30 至 60 分钟内看懂一个领域 | 领域骨架、核心概念、知识关系、快速学习顺序 |
| 项目成果 `project` | 想完成一个明确的 Demo 或实际成果 | 快速认知底座、成果倒推路径、技能节点、验收标准 |
| 考试证书 `exam` | 想备考或取得证书 | 考点地图、知识点层级、真题示例、阶段复习路线 |

## 安装

将整个 `learn-a-domain` 目录放到 Codex 的个人 Skill 目录：

```text
%USERPROFILE%\.codex\skills\learn-a-domain
```

然后重新打开 Codex 任务，在可用 Skills 中确认 `learn-a-domain` 已出现。

## 目录结构

```text
learn-a-domain/
├─ SKILL.md                  # Skill 主流程与触发说明
├─ agents/openai.yaml        # 显示名称和默认提示
├─ assets/web-template.html  # 本地网页模板
├─ references/               # 模式、资料、安全与交付规范
└─ scripts/                  # 地图、网页生成与检查工具
```

## 本地检查

进入 Skill 目录后运行：

```powershell
python scripts/test_tools.py
```

针对一次真实交付，可依次运行：

```powershell
python scripts/validate_delivery.py <delivery.json>
python scripts/render_formal_map.py <delivery.json> --output <knowledge-map.svg>
python scripts/build_web.py <delivery.json> --output <index.html>
python scripts/validate_artifacts.py --delivery <delivery.json> --formal-map <knowledge-map.svg> --beautified-map <image2-map.png> --web <index.html>
```

## 设计原则

1. 先问清目标，再生成地图。
2. 先建立快速认知，再叠加项目或考试路径。
3. 地图展示具体要学的知识点，而不是只有宽泛分类。
4. 资料服务于学习节点，不单独堆成资源列表。
5. 正式结构图保证内容准确，Image2 负责视觉美化，本地网页负责交互浏览。
6. 无法核实的时效性、权威性或争议内容必须明确标注。

## 说明

本仓库中的内容用于学习导航与知识框架搭建，不替代医疗、法律、投资等领域的专业意见。涉及高风险领域时，应继续核验权威资料并咨询具备资质的专业人士。

