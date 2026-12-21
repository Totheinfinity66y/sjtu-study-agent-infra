---
name: canvas-sync-manager
version: 2.0.0
description: |
  Canvas 课程同步管理器
  功能：下载课件、作业、素材，自动组织目录结构
  触发场景:
  (1) "同步课程"、"下载课件"、"刷新作业"
  (2) "下载某课程所有内容"
  (3) 指定课程ID同步
  触发词: 同步, 下载, 课件, 作业, 素材, refresh, sync, download
---

> ⚠️ **已废弃 — 2026-09-21**
>
> 本文件与真实工具链已漂移，**请勿据以执行**，保留仅为历史参考。
> 操作权威 → `<WORKSPACE>\AGENTS.md`
>
> 主要失真点：基于已消失的 `sync_courses.py` CLI


# Canvas 同步管理器

## 核心脚本

```python
# 主同步脚本
<OPENCLAW_SJTU>\scripts\sync_courses.py

# Canvas API
<OPENCLAW_SJTU>\scripts\canvas_api.py
```

## 命令行用法

```powershell
cd <OPENCLAW_SJTU>\scripts
$env:PYTHONIOENCODING="utf-8"

# 同步所有课程（课件+作业+媒体）
python sync_courses.py

# 同步指定课程全部内容
python sync_courses.py --course 93512

# 仅同步课件
python sync_courses.py --slides-only

# 仅同步作业
python sync_courses.py --homework-only

# 仅同步媒体
python sync_courses.py --media-only

# 同步指定课程的作业
python sync_courses.py --course 93513 --homework-only
```

## 课程 ID 映射

| ID | 课程名 | 本地路径 |
|----|--------|----------|
| 94579 | 机器学习 | `<WORKSPACE>\机器学习\` |
| 93641 | 人工智能基础 | `<WORKSPACE>\人工智能基础\` |
| 93510 | 功能基因组学（已结束） | `<WORKSPACE>\功能基因组学\` |
| 92878 | 数学的天空 | `<WORKSPACE>\数学的天空\` |
| 93659 | 科技实习与创新 | `<WORKSPACE>\科技实习\` |
| 93512 | 生物信息学（C类） | `<WORKSPACE>\生物信息学（C类）\` |
| 93513 | 生物统计方法 | `<WORKSPACE>\生物统计方法\` |

## 目录结构生成

脚本自动创建以下结构：

```
[CourseName]/
├── slides/                    # 课件（按 Week_XX 分类）
│   ├── Week_01/
│   │   └── [课件文件]
│   └── Week_02/
├── homework/                  # 作业（按日期分类）
│   ├── 2026-09-15_Lab1/
│   │   ├── 作业详情.txt      # 作业描述
│   │   ├── [作业附件]
│   │   └── code/             # 代码存放处
│   └── 2026-09-22_HW2/
├── reference/                 # 参考资料
├── media/                     # 视频、图片
└── project/                   # 大作业（空文件夹）
```

## 作业文件夹命名规则

```
格式: YYYY-MM-DD_作业名
示例: 2026-09-15_Lab1_R语言基础
      2026-10-01_HW2_线性回归
```

**注意**: 
- 无截止日期的作业使用 `未排期_作业ID_作业名`
- `作业详情.txt` 必须与作业附件在同一目录

## API 调用方式

如需直接调用 Canvas API：

```python
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.path.insert(0, r'<OPENCLAW_SJTU>\scripts')

from canvas_api import (
    list_courses,           # 列出所有课程
    list_assignments,       # 列出课程作业
    get_assignment,         # 获取作业详情
    list_course_files,       # 列出课程文件
    download_file,          # 下载单个文件
    get_all_upcoming_ddls      # 获取所有未来DDL
)

# 列出所有课程
for c in list_courses():
    print(f"[{c['id']}] {c['name']}")

# 获取作业列表
assignments = list_assignments(93512)  # 生物信息学
for a in assignments:
    print(f"{a['name']} - 截止: {a.get('due_at')}")

# 获取DDL汇总
ddls = get_all_upcoming_ddls()
print(f"共 {len(ddls)} 个未来作业")
for d in ddls[:5]:
    print(f"  [{d['course']}] {d['assignment']} → {d['due_local']}")
```

## 同步逻辑

### 课件同步 (`sync_slides`)

1. 获取课程文件列表
2. 按文件名判断是否为课件（包含 lecture, 讲义, slides, 第X讲 等关键词）
3. 检测课时号（Week_XX）
4. 下载到对应 `slides/Week_XX/` 目录
5. 跳过已存在且大小相同的文件

### 作业同步 (`sync_homework`)

1. 获取作业列表
2. 为每个作业创建日期文件夹
3. 下载作业附件
4. 保存作业详情到 `作业详情.txt`
5. 创建 `code/` 子文件夹
6. 验证每个文件

### 媒体同步 (`sync_media`)

1. 获取课程文件列表
2. 识别视频（.mp4, .avi, .mov）和图片（.png, .jpg）
3. 下载到 `media/` 目录

## 输出格式

```
[17:28:30] [INFO] ==================================================
[17:28:30] [INFO] 同步课程: 生物信息学（C类）(ID: 93512)
[17:28:30] [INFO] 保存至: <WORKSPACE>\生物信息学（C类）
[17:28:30] [INFO] ==================================================
[17:28:31] [OK] 课件: 生物信息学 Week_01.pdf -> Week_01/
[17:28:32] [OK] 作业: Lab1 -> 2026-09-15_Lab1/
[17:28:33] [INFO]   -> 新增: 3, 跳过: 12
```

## 错误处理

- 下载失败: 最多重试 3 次
- 文件损坏: 记录警告并删除损坏文件
- API 错误: 跳过该课程继续下一个

## 验证要求

**所有下载的文件必须验证后才能报告为成功**

验证方法见 `file-validator.md` 技能。

## 注意事项

1. **必须设置 UTF-8 编码**: `$env:PYTHONIOENCODING="utf-8"`
2. **作业详情必须下载**: 保存到 `作业详情.txt`
3. **代码文件夹必须创建**: `homework/YYYY-MM-DD_作业名/code/`
4. **project 文件夹必须存在**: 为大作业留空
