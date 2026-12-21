---
name: sjtu-canvas-api
description: 通过 REST API 访问上海交通大学 Canvas LMS（oc.sjtu.edu.cn）。覆盖 me / courses / assignments（ddls）/ submissions / grades / modules / files / announcements 端点。用于用户提到"canvas"、"看板"、"DDL"、"作业截止"、"课程成绩"、"GPA"、"课件在哪"、"module"、"作业提交"、"quiz"、"分数"等时。
---

> ⚠️ **已废弃 — 2026-09-21**
>
> 本文件与真实工具链已漂移，**请勿据以执行**，保留仅为历史参考。
> 操作权威 → `<WORKSPACE>\AGENTS.md`
>
> 主要失真点：域名写成 `canvas.sjtu.edu.cn`（应为 `oc.sjtu.edu.cn`）；凭证路径不存在


# SJTU Canvas API

## 认证

- Base URL: `https://oc.sjtu.edu.cn/api/v1/`
- Auth Header: `Authorization: Bearer <token>`
- Token 存放：本地 `<WORKSPACE>\openclaw-sjtu\config.json`（profile: `canvas_profiles.student`）（不要写到仓库）
- 缺失 token → 提示用户提供 `oc.sjtu.edu.cn → Account → Settings → New Access Token`

## Python 调用规范

```python
import sys, requests

# 正确做法：直接用已验证的本地库，不要自己读 config / 拼 token
sys.path.insert(0, r"<WORKSPACE>\openclaw-sjtu\scripts")
import canvas_api as C

#   C.get_me() / C.list_courses() / C.list_assignments(cid)
#   C.get_assignment(cid, aid) / C.get_my_submission(cid, aid)
#   C.list_course_files(cid) / C.download_course_files(...)
HDRS = C.headers()                              # 已含 Bearer token
BASE = C.get_base_url() + "/api/v1"             # https://oc.sjtu.edu.cn

def get(path, **params):
    """分页自动合并；用 per_page=100 减少轮询"""
    url = f"{BASE}{path}"
    out = []
    while url:
        r = requests.get(url, headers=HDRS, params=params, timeout=15)
        r.raise_for_status()
        out += r.json()
        url = r.links.get("next", {}).get("url")
        params = {}  # next URL 已含 query
    return out
```

## 端点速查

| Path | 用途 | 备注 |
|------|------|------|
| `/users/self` | 当前用户 | 校 ID / 邮箱 / 名字 |
| `/courses?enrollment_state=active` | 在读课程 | 需 `?per_page=100` |
| `/courses/<id>/assignments?order_by=due_at` | DDL 列表 | **核心场景** |
| `/courses/<id>/assignments/<aid>` | 单作业详情 | 含 description (HTML) |
| `/courses/<id>/assignments/<aid>/submissions/<uid>` | 我的提交 | 分数 / 状态 |
| `/courses/<id>/enrollments?user_id=self` | 我的角色 | student/ta/teacher |
| `/courses/<id>/modules` | 模块树 | 文件入口 |
| `/courses/<id>/files?per_page=100` | 课件列表 | 与 modules 结合 |
| `/courses/<id>/discussion_topics` | 讨论区 | 看板/通知 |
| `/courses/<id>/announcement_channels` / `discussion_topics?only_announcements=true` | 公告 | |
| `/calendar_events?start_date=<>&end_date=<>` | 校历 DDL | 多课程聚合 |

## 触发场景

- "这周有什么 DDL" → `assignments` 拿 due_at 排序
- "X 课程分数" → `submissions/self`
- "X 课课件在哪" → `modules` + `files`
- "X 课作业交了没" → `submissions/self.workflow_state`
- "GPA" → 多次 `submissions/self` 聚合（注意分数制可能不同）

## 输出格式

- **DDL 列表**：Markdown 表格 — 课程 | 作业 | due_at (本地时区) | URL
- **成绩**：Markdown 表格 — 作业 | 提交时间 | 分数 | 出勤影响
- **课件文件**：Markdown 列表 — 文件名 | 类型 | URL | size
- **不要**把 API JSON 原样吐给用户 — 永远抽取列

## 时区

- Canvas 返回的 `due_at` 是 **UTC ISO8601**（如 `2025-09-21T13:59:00Z`）
- 给用户看时必须转 **Asia/Shanghai（UTC+8）**
- 提醒：跨午夜的 DDL（23:59 UTC = 07:59+1d CST）要特别说明

## 速率与容错

- 单页最多 100 (`per_page=100`)
- HTTP 401 → token 过期，提示重发
- HTTP 403 → 用户没权限 / 课程未开课
- HTTP 429 → 看 `Retry-After` 头，等比拉
- 失败重试用 `requests.Session().mount("https://", HTTPAdapter(max_retries=3))`

## 课件解析

当用户要"把 X 课第 N 周的课件提取成 Markdown"：
- **本 skill 只负责拿到 file URL**
- 实际的 PPTX/PDF/DOCX → Markdown 转换交给 `canvas-file-extract`

## 反模式

- ❌ 不要把 token 写到任何 repo 文件、`AGENTS.md`、`.cursor/skills/` 内
- ❌ 不要用 GET 做修改（提交作业/打分）— 那应是 PUT/POST，且本 skill 默认只读
- ❌ 不要假设 Canvas 分数是百分制 — 可能是字母等级、Pass/Fail、自定义
- ❌ 不要在没有 `enrollment_state=active` 时拉所有课 — 会拉到教师/已结束的课程
