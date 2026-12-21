---
name: shuiyuan-search
description: 在上海交通大学饮水思源社区（shuiyuan.sjtu.edu.cn）搜索话题或帖子。用于用户提到"水源"、"饮水思源"、"shuiyuan"、搜索帖子、找讨论、转段、直博、强基、保研、考研、出国、课程评价、教授评价、转专业等交大学生事务时。返回主题列表与命中帖子片段。
---

> ⚠️ **已废弃 — 2026-09-21**
>
> 本文件与真实工具链已漂移，**请勿据以执行**，保留仅为历史参考。
> 操作权威 → `<WORKSPACE>\AGENTS.md`
>
> 主要失真点：本 agent 不加载 Cursor skill；水源操作见 AGENTS.md §3.4


# Shuiyuan Search

## 工具

本地脚本：`$OPENCLAW_HOME/scripts/shuiyuan_discourse.mjs`

```bash
node "$OPENCLAW_HOME/scripts/shuiyuan_discourse.mjs" search "<query>" [--max-results <n>] [--max-post-results <n>]
```

- 凭证由脚本自动从 `~/.openclaw/skills-data/shuiyuan-discourse/auth.json` 读取，**不要在终端日志里打印 token**
- 支持 Discourse 原生 operator：`topic:<id>`、`in:title`、`user:<username>`、`category:<id>`、`tags:<slug>`、`before:`、`after:`

## 触发场景

- 用户问"搜一下交大 X 相关帖子"
- 用户给一个关键词想找已有讨论（强基、转段、转专业、夏令营、九推、教授选课等）
- 用户想看某 topic 内某关键词（如 `topic:160546 生物 直博`）

## 搜索策略

1. **首选一次直查**：用最具体的关键词（如"强基 转段 直博"而非"强基 转段"）。
2. **角度不足时换说法**：
   - 中文不通则改简称/学科名（生医科、生统、数学、物理、化学）
   - 加学科修饰（"生命学院"、"医学院"、"电院"）
   - 加年级（"20 级"、"21 级"、"22 级"、"23 级 强基"）
3. **从结果里找线索**：summary 里看下相关 topic 的回复数和创建时间，**回复数 > 200 或创建时间 > 2 年的总帖优先**（往往聚合了所有经验）。
4. **官方公告 topic 注意看 `category_id: 37`**（行政公告）；学生讨论在 `89 / 96 / 97`。

## 输出格式

搜索返回 JSON 含 `results`（topic）和 `post_results`（命中楼层）。展示给用户时：

- 先按回复数排序（最重要的总帖在最前）
- topic 显示成 Markdown 表格：`标题 | 回复数 | 日期 | URL`
- 单条命中楼层带 `用户名 / 楼号 / snippet`，URL 用 `https://shuiyuan.sjtu.edu.cn/t/topic/<id>/<n>`

## 反模式

- ❌ 不要把搜索 JSON 整段贴回给用户 — 提取成表格或要点清单
- ❌ 不要在没有结果时假装搜到 — 老实用空 topic/post 列表告知用户并建议换关键词
- ❌ 不要用 Python `requests.search.json` 直接打 — 走脚本封装的 `node shuiyuan_discourse.mjs` 才带 auth

## 何时升级到 `shuiyuan-topic-read`

若搜到的 topic 回复数 > 30：
- 自动调用 `shuiyuan-topic-read` 拉全文
- 若 > 100 楼，先告诉用户"全文较长，先看前 30 楼/最近 30 楼是否够用"
