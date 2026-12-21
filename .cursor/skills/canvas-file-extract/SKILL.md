---
name: canvas-file-extract
description: 把 Canvas 课件（PPTX / PDF / DOCX / DOC / PPT / XLSX → Markdown）解析成可读 Markdown。配套 `sjtu-canvas-api` 使用：当用户提到"提取课件"、"把 PPT 转 md"、"PDF 提文字"、"下载课件"、docx → md、生成讲义、复习备考等时调用。
---

> ⚠️ **已废弃 — 2026-09-21**
>
> 本文件与真实工具链已漂移，**请勿据以执行**，保留仅为历史参考。
> 操作权威 → `<WORKSPACE>\AGENTS.md`
>
> 主要失真点：本 agent 不加载 Cursor skill；提取需求见 AGENTS.md


# Canvas File Extract

## 工作流

```
[Canvas URL] -> [下载到本地] -> [格式分流] -> [Markdown] -> [cite/<course>/<week>.md]
```

1. **下载**：从 Canvas file URL 用 `requests.get + Bearer token` 流式写入（防止内存爆）
2. **格式分流**：根据扩展名选不同解析器（见下表）
3. **规范化**：把 PPT/DOCX 中的 heading/font size 推断映射到 Markdown heading level；图保留文件名引用；表格 → Markdown 表格
4. **存档路径**：`<WORKSPACE>\course_notes\<course_slug>\<week>-<file_slug>.md`

## 解析器选择

| 文件类型 | 推荐库 | 说明 |
|---------|--------|------|
| `.pdf` | `pymupdf` (fitz) | 首选；双栏自动识别；中文不丢字 |
| `.pptx` / `.ppt` | `python-pptx` + `pymupdf` 兜底 | pptx 抽 `slide.shapes.text` + notes；ppt 需先 `unoconv --convert-to pdf` |
| `.docx` | `python-docx` | 段落 + 表格 + 标题映射 `style.name` |
| `.doc` | `pymupdf` (经 LibreOffice 转 PDF) | 旧格式，需要 LibreOffice headless |
| `.xlsx` | `openpyxl` | 仅作表格入库，可选 |
| `.txt` / `.md` | 直接 cp | |

## Python 关键骨架

```python
import fitz  # pymupdf
def pdf_to_md(path):
    doc = fitz.open(path)
    md = []
    for i, page in enumerate(doc, 1):
        md.append(f"\n---\n## Page {i}\n")
        md.append(page.get_text("text"))  # text / blocks / dict
        # 表格和图：page.get_text("dict") 再遍历 block 类型
    return "\n".join(md)
```

```python
from pptx import Presentation
def pptx_to_md(path):
    prs = Presentation(path)
    md = []
    for i, slide in enumerate(prs.slides, 1):
        md.append(f"\n---\n## Slide {i}\n")
        for shape in slide.shapes:
            if shape.has_text_frame:
                for p in shape.text_frame.paragraphs:
                    line = "".join(r.text for r in p.runs).strip()
                    if line: md.append(line + "\n")
        if slide.has_notes_slide:
            md.append(f"\n> 备注：{slide.notes_slide.notes_text_frame.text}\n")
    return "\n".join(md)
```

```python
from docx import Document
def docx_to_md(path):
    doc = Document(path)
    out = []
    for p in doc.paragraphs:
        lvl = min(6, (p.style.name.count("Heading") * 1)) or None
        # Heading 1 -> "#"
        if p.style.name.startswith("Heading"):
            out.append("#" * int(p.style.name.split()[-1]) + " " + p.text + "\n")
        elif p.text.strip():
            out.append(p.text + "\n")
    for tbl in doc.tables:
        out.append(_table_to_md(tbl))
    return "\n".join(out)
```

## 触发场景

- 用户说"把 X 课件转成 markdown"→ 用 `sjtu-canvas-api` 拿 file_id → 此 skill 处理
- 用户上传本地 .pptx / .pdf → 直接处理
- 用户批改论文（.docx）→ 提取文本，做 diff/批注

## 编码与字体

- 全部强制 UTF-8
- 中文 PDF 偶发 "CIDToGMap" 错误：pymupdf 用 `page.get_text("text", sort=True)`，或 `font=` 参数指字体
- 出现 `[外文方块]` → 该 PDF 是嵌入 subset 字体缺字；用 OCR 兜底（`pytesseract` + `pdf2image`），**告诉用户 OCR 慢且质量参差**

## 重型作业 / 限速

- 单 PPTX > 50 MB → 先问用户"要全部 slides 还是只要正文文本（跳过图）？"
- 整个学期课件批量提取 → 加进度条（`tqdm`），每文件后调 `flush`
- 不要并发下载 Canvas 文件（会被 rate limit）

## 与 `sjtu-canvas-api` 衔接

```python
# 文件搜索由 canvas-api skill 完成，输出形如:
# {"file_id": 12345, "display_name": "week3.pptx", "url": "https://..."}
# 本 skill 接 url/download + format dispatch
```

## 反模式

- ❌ 不要把 Canvas 课件原文整文件 dump 到 chat — 写文件 + 给用户 200 字摘要
- ❌ 不要 OCR 全 PDF — 先看文本层是不是空的
- ❌ 不要尝试解析 `.key`（iWork） — 先提示用户在 Mac 上转 PDF
- ❌ 不要忽略损坏页 — 在 markdown 末尾加 `<!-- missing pages: 12, 13 -->` 注释
