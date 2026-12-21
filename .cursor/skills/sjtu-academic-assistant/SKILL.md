---
name: sjtu-academic-assistant
description: 编排 layer：综合 SJTU 学生的 canvas / 水源 / 课程 / 项目 / 复习 / 转段 / 强基等混合请求，自动分派给 sjtu-canvas-api / canvas-file-extract / shuiyuan-search / shuiyuan-topic-read 之一或多者。这是默认入口 skill，agent 接到 SJTU 学生事务请求时优先加载。
---

> ⚠️ **已废弃 — 2026-09-21**
>
> 本文件与真实工具链已漂移，**请勿据以执行**，保留仅为历史参考。
> 操作权威 → `<WORKSPACE>\AGENTS.md`
>
> 主要失真点：域名与凭证路径错误；本 agent 不加载 Cursor skill，操作细节见 AGENTS.md


# SJTU Academic Assistant

## 这是入口 / 编排 skill

不直接执行具体 IO — 而是判断该调用下面哪一个：

```
shuiyuan-search        —— 社区经验/讨论
shuiyuan-topic-read    —— 读完某个具体帖
sjtu-canvas-api        —— 课程/作业/分数/课件位置
canvas-file-extract    —— 把课件转成可读文本
```

## 分派规则

| 用户表述 | 先调 | 后调 |
|---------|------|------|
| "X 课 X 作业 DDL" | `sjtu-canvas-api assignments` | — |
| "X 课件在哪 / 提取 X 课件" | `sjtu-canvas-api files` | `canvas-file-extract` |
| "水源搜 X" | `shuiyuan-search` | 看结果再决定 |
| "读完这个水源帖" | `shuiyuan-search` 取 topic_id | `shuiyuan-topic-read` |
| "GPA / 成绩汇总" | `sjtu-canvas-api submissions` | 本地聚合计算 |
| "强基 转段 / 直博" | `shuiyuan-search` | 按命中转 `shuiyuan-topic-read` |
| "X 教授 / X 课评价" | `shuiyuan-search` | — |
| "X 文件转 md"（不一定是 Canvas） | `canvas-file-extract`（重用解析器） | — |
| "X 课复习提纲" | `canvas-file-extract` 提取课件 | 本 skill 编排压缩 |

## 多步请求的组合示例

> "帮我在水源搜一下生物医学科学强基转段的帖子，把最相关的那个转给我"

1. `shuiyuan-search "生物 强基 转段 直博"` —— 拿若干 topic
2. 排序/选择最相关的（一般取回复数最多的总帖或分类最匹配的）
3. `shuiyuan-topic-read <id>` —— 拉全文
4. 转成 Markdown 落盘到 `shuiyuan_topics/`

> "我这门课的课件，整理成一页的复习提纲"

1. `sjtu-canvas-api courses` —— 找到当前学期这门课
2. `sjtu-canvas-api modules` / `files` —— 列出全部课件
3. 用户选目标文件 → `canvas-file-extract`
4. 本 skill 对提取结果做要点压缩（用户给要求：考试型 / 项目型 / 概念图型）

## 身份与默认假设

- **User 是上海交通大学**学生（Bachelor3 = 大三）
- 默认学期上下文：在 `<WORKSPACE>\config\current_term.json`（若不存在则提示用户填）
- 默认导出目录：
  - 课件 Markdown → `<WORKSPACE>\course_notes\<course>\`
  - 水源帖子 → `<WORKSPACE>\shuiyuan_topics\`
- 默认凭证位置（在用户文件中托管，**不写在 repo**）：
  - Canvas: `<WORKSPACE>\openclaw-sjtu\config.json`（profile: `canvas_profiles.student`）
  - Shuiyuan: `~/.openclaw/skills-data/shuiyuan-discourse/auth.json`

## 协调策略

- **多 skill 并行**：当请求"找到 X 文件并转 md"时，先 `canvas-api` 找 URL，**不等用户回复**直接触发 `canvas-file-extract`
- **失败回退**：如果某个 skill 报 `auth missing` — 不重试；提示用户去 `Settings → Tokens` 拿新 token
- **结果合并**：当多 skill 都返回 Markdown，写成"主文件名 + 各 skill 输出 section" 的组合文档
- **隐私**：任何 token / cookie / auth.json 不写到对话历史或导出文件里

## 反馈闭环

- 完成后让用户对结果打分（"有用/没用/部分有用"），把偏好记入 `.cursor/rules/academic-context.mdc` 的偏好段
- 遇到用户连续 2 次说"太啰嗦" → 自动把后续输出压到 ≤ 200 字 + 关键 URL
- 遇到用户连续 2 次说"漏了关键信息" → 在下一个输出开始时显式列假设与盲点

## 不应做的事

- ❌ 不要试图调用没列出的 skill（"zotero"、"github" 等不在本 skill 范围 — 那是别的 skill / 工具的责任）
- ❌ 不要假定中国大陆网络环境能直接打开所有链接（oc.sjtu.edu.cn / shuiyuan.sjtu.edu.cn 是交大内网或特定网络能访问；跨网失败时如实报错）
- ❌ 不要忽略"找不到"的回复 — 用户最讨厌你把失败包装成"我找到了一些（其实没找到）"
