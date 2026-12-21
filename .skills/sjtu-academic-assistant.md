---
name: sjtu-academic-assistant
version: 3.0.0
description: |
  上海交通大学 Canvas 学业助手主入口（对接 GitHub xhh678876/sjtu-canvas v3 API）
  协调其他技能完成：课程同步、作业管理、文件验证、DDL 汇总、成绩查询等任务
  触发场景:
  (1) "同步课程"、"刷新课件"、"下载所有"、"查看课程"
  (2) "下载作业"、"查看DDL"、"截止日期"、"未来作业"
  (3) "提交作业"、"上传文件"
  (4) "查看成绩"、"均分"
  (5) "删除XX"、"移动文件"、"重命名"
  (6) "总结课件"、"提取PPT内容"、"转Markdown"
  触发词: Canvas, 同步, 下载, 作业, DDL, 课件, 成绩, 提交, sjtu, 学业, 总结, 提取
---

> ⚠️ **已废弃 — 2026-09-21**
>
> 本文件与真实工具链已漂移，**请勿据以执行**，保留仅为历史参考。
> 操作权威 → `<WORKSPACE>\AGENTS.md`
>
> 主要失真点：课程 ID 与在读状态未核实；`sync_courses.py` 已不存在


# 上海交通大学 Canvas 学业助手（v3）

## 概述

这是本项目的**主入口技能**，基于 GitHub `xhh678876/sjtu-canvas` v3 版脚本实现，负责接收用户请求并协调其他技能完成任务。

## 当前已安装脚本

```
<OPENCLAW_SJTU>\
├── config.json                    # Canvas token + base_url
└── scripts\
    ├── canvas_api.py              # Canvas API 核心（已修复 f-string bug）
    ├── file_extractor.py          # PPT/PDF/DOCX → Markdown
    └── calendar_sync.py           # macOS only（Windows 跳过）
```

旧脚本已备份至 `<OPENCLAW_SJTU>\scripts_backup_20260920\`。

## 依赖技能

| 子技能 | 文件 | 用途 |
|--------|------|------|
| Canvas 同步管理 | `canvas-sync-manager.md` | 下载课件、作业、素材 |
| 文件验证器 | `file-validator.md` | 验证下载文件完整性 |
| 作业管理器 | `homework-manager.md` | 作业提交与格式检查 |
| 课程结构管理 | `course-structure-manager.md` | 维护目录规范 |

## 任务路由

### 同步类任务

| 用户请求 | 执行技能 | 命令 |
|----------|----------|------|
| 同步所有课程 | `canvas-sync-manager` | `python sync_courses.py` |
| 下载某课程课件 | `canvas-sync-manager` | `python sync_courses.py --course <id> --slides-only` |
| 下载作业 | `canvas-sync-manager` | `python sync_courses.py --course <id> --homework-only` |
| 查看课程列表 | 直接调用 API | `list_courses()` |

### 作业类任务

| 用户请求 | 执行技能 | 操作 |
|----------|----------|------|
| 提交作业 | `homework-manager` | 验证 → 上传 → 确认 |
| 检查作业格式 | `homework-manager` | 读取代码 → 语法检查 |
| 查看未交作业 / DDL | 直接调用 API | `get_all_upcoming_ddls()` |
| 查看未来 7 天 DDL | 直接调用 API | `get_all_upcoming_ddls()` 过滤 |

### 课件总结任务（v3 新功能）

| 用户请求 | 操作 |
|----------|------|
| 总结这个 PPT | `python file_extractor.py <pptx路径>` 然后 LLM 总结 |
| 提取 PDF 内容 | `python file_extractor.py <pdf路径>` |
| 批量导出 Markdown | `python file_extractor.py <目录> <输出目录>` |

### 成绩任务

| 用户请求 | 操作 |
|----------|------|
| 查看所有成绩 | `python canvas_api.py grades` |
| 单课程成绩 | `get_course_grades(course_id)` |

### 文件管理类任务

| 用户请求 | 执行技能 | 操作 |
|----------|----------|------|
| 删除文件/文件夹 | `course-structure-manager` | 确认 → 存档 → 删除 |
| 移动/重命名 | `course-structure-manager` | 确认 → 存档 → 移动 |
| 整理目录结构 | `course-structure-manager` | 扫描 → 报告 → 整理 |

## 标准执行流程

### 课程同步流程

```
1. 接收用户请求（如"同步生物信息学"）
2. 调用 canvas-sync-manager
3. 执行: Set-Location <OPENCLAW_SJTU>\scripts
         $env:PYTHONIOENCODING="utf-8"
         python sync_courses.py --course <course_id>
4. 调用 file-validator 验证每个新文件
5. 报告同步结果
```

### DDL 查询流程

```powershell
Set-Location <OPENCLAW_SJTU>\scripts
$env:PYTHONIOENCODING="utf-8"
python canvas_api.py ddls
```

### 课件总结流程

```powershell
Set-Location <OPENCLAW_SJTU>\scripts
$env:PYTHONIOENCODING="utf-8"
python file_extractor.py "<WORKSPACE>\生物统计方法\slides\Week_02\lecture.pptx"
# 截取输出 → 用 LLM 生成摘要
```

### 作业提交流程

```
1. 接收用户请求（如"提交作业"）
2. 询问用户本地文件路径
3. 调用 homework-manager 验证代码
4. 调用 file-validator 验证所有文件
5. 调用 submit_assignment() 执行提交
6. 确认提交成功
```

## 课程 ID 映射（v3 当前学期）

```python
COURSE_MAP = {
    94579: "机器学习",                       # 本学期新增
    93659: "科技实习与创新－生物科学（2）",
    93641: "人工智能基础",
    93513: "生物统计方法",
    93512: "生物信息学（C类）",
    92878: "数学的天空",
}
# 已结束: 93510 功能基因组学
```

## 本地目录

```
<WORKSPACE>\
├── 机器学习/                       # 新增
├── 科技实习/
├── 人工智能基础/
├── 生物统计方法/
├── 生物信息学（C类）/
└── 数学的天空/
```

## v3 新版 API 函数清单

```python
# 用户
get_me()                              # 当前用户信息
list_courses()                        # 所有活跃课程

# 文件
list_course_files(course_id)          # 课程文件列表
list_course_folders(course_id)        # 课程文件夹
download_file(url, save_path)         # 下载单个文件
download_course_files(cid, name, dir) # 批量下载（支持扩展名过滤）

# 作业
list_assignments(course_id)           # 作业列表
get_assignment(course_id, aid)        # 作业详情
get_my_submission(cid, aid)           # 我的提交状态
submit_assignment(cid, aid, [paths])  # 提交作业

# 成绩
get_course_grades(course_id)          # 单课程成绩

# 讨论
list_discussions(course_id)           # 讨论列表
get_full_discussion(cid, topic_id)    # 讨论详情

# DDL
get_all_upcoming_ddls()               # 所有未来 DDL（含课程/作业/due_local）

# 日历（macOS only）
list_calendar_events(course_ids, start, end)
```

## 环境要求

- Python 环境: 系统 Python 3.13.9
- 依赖包: `requests`, `python-pptx`, `pdfplumber`, `python-docx`
- Canvas Token: 已配置在 `<OPENCLAW_SJTU>\config.json`
- 必须使用 `$env:PYTHONIOENCODING="utf-8"` 确保中文输出

## 调试清单（v3 安装验证）

| 项 | 状态 |
|----|------|
| Python 依赖 | ✅ requests 2.32.5, python-pptx 1.0.2, pdfplumber 0.11.10, python-docx 1.2.0 |
| config.json | ✅ 已创建（仅含 token，不含 JAccount 凭据） |
| `python canvas_api.py me` | ✅ 返回 郭佳熹 (ID: 509518) |
| `python canvas_api.py courses` | ✅ 返回 6 门课程 |
| `python canvas_api.py ddls` | ✅ 返回 3 个未来作业 |
| `python canvas_api.py grades` | ✅ 学期初无成绩（正常） |
| `python file_extractor.py *.pptx` | ✅ PPTX 提取正常 |
| `python file_extractor.py *.pdf` | ✅ PDF 提取正常 |
| macOS 日历同步 | ⏭️ 跳过（Windows 环境） |

## 注意事项

1. **必须验证**: 所有下载的文件必须通过 `file-validator` 验证
2. **必须确认**: 删除、移动、重命名操作必须用户确认
3. **建议存档**: 重大操作前建议创建 git 存档快照
4. **报告格式**: 使用表格展示下载/同步结果
5. **安全**: `config.json` 不应存放 JAccount 密码等敏感凭据
6. **f-string bug 已修复**: 原 `f"{get_base_url()/api/...}"` 缺 `+` 的 bug 已修正
