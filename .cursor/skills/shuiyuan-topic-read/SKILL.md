---
name: shuiyuan-topic-read
description: 按 ID 拉取饮水思源指定 topic 的全部楼层，用于"读完这个帖"、"看楼上 /N 楼"、"转储 / dump 这个 topic"等场景。会分页拉全文，支持断点续读，并把楼层整理成 Markdown 供后续研读。
---

> ⚠️ **已废弃 — 2026-09-21**
>
> 本文件与真实工具链已漂移，**请勿据以执行**，保留仅为历史参考。
> 操作权威 → `<WORKSPACE>\AGENTS.md`
>
> 主要失真点：本 agent 不加载 Cursor skill；水源操作见 AGENTS.md §3.4


# Shuiyuan Topic Read

## 工具

```bash
node "$OPENCLAW_HOME/scripts/shuiyuan_discourse.mjs" topic <topic_id> \
  [--post-limit <n>] [--start-post-number <n>] [--max-batches <n>] \
  [--max-read-length <n>] [--include-html]
```

- `--post-limit` 默认 5，单次最多返回 30
- `--start-post-number` 用于翻页（接续上一批的 `start + limit`）
- 默认 `--max-read-length 1200`（截断长楼）；读全文用 `--max-read-length 8000` 以上
- 大帖（>200 楼）用 `--max-batches 5` 限速，避免一次拖死

## 工作流程

1. **先估规模**：从 search 拿到 `posts_count`，决定拉几次。
2. **首次用 `--post-limit 20`**：长帖够看主帖 + 关键回复，短帖一次拿完。
3. **若 `meta.has_more = true`**：再以 `--start-post-number = last+1` 继续拉，直到 `has_more = false`。
4. **输出**：
   - 默认在 chat 里只列楼层摘要（楼号 / 用户 / 时间 / 一句话）
   - 用户要"完整正文"或"全部楼" → 转成 Markdown 文件存到 `<WORKSPACE>\shuiyuan_topics\topic-<id>-<slug>.md`，附 meta JSON

## Markdown 模板

```markdown
# 水源 topic <id> 全文转录

**来源**：https://shuiyuan.sjtu.edu.cn/t/topic/<id>
**标题**：<title>
**作者**：<username (楼主)>
**创建时间**：<ISO timestamp 转 UTC+8>
**分类**：<category>
**总楼数**：<posts_count>
**转录时间**：<today>

---

## 楼 1 — <username>
> <raw markdown>

---

## 楼 N — <username> ⭐
> <raw markdown>

> 💡 *<note>*

---

## 📌 关键信息提取
...
```

## 重要规则

- **长楼截断判断**：如果 `raw_len > 实际显示长度` 且 `truncated: true`，标 "正文截断" 并提示用户要用 `--max-read-length 8000`
- **图片附件**：保留 image_urls 列表；不下载/展示 secure-uploads 内容（认证要求特殊 header）
- **二次确认（>200 楼）**：先问用户"要全部 X 楼还是只要关键/最近 N 楼？"，避免无意义拉取
- **不要复读"沙发"等灌水楼**：可省，但应在 meta JSON 里标注 `floor_count_in_md` 与 `posts_count` 对比

## 输出文件命名约定

```
<WORKSPACE>\shuiyuan_topics\topic-<id>-<slug>.md
<WORKSPACE>\shuiyuan_topics\topic-<id>-<slug>.meta.json
```

- `<slug>` 取 topic title 的拼音首字母或英文简写，去空格/标点
- meta JSON 记录 `fetched_posts` / `pages_fetched` / `credibility_notes`

## 反模式

- ❌ 不要一次 `--post-limit 1000` 拉超大 topic（会超时）
- ❌ 不要把 raw JSON 当聊天回复展示（噪音太大）
- ❌ 不要把 secure-upload 的图片 URL 直接当外链贴
