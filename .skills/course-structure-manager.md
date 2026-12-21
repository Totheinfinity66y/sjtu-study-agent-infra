---
name: course-structure-manager
version: 2.0.0
description: |
  课程结构管理器 - 维护目录规范、处理文件操作、存档管理
  功能：目录结构检查、文件操作确认、git存档、安全删除
  触发场景:
  (1) "整理目录"、"检查结构"
  (2) "删除XX"、"移动文件"、"重命名"
  (3) "创建存档"、"提交git"
  触发词: 整理, 删除, 移动, 重命名, 存档, git, structure, organize
---

> ⚠️ **已废弃 — 2026-09-21**
>
> 本文件与真实工具链已漂移，**请勿据以执行**，保留仅为历史参考。
> 操作权威 → `<WORKSPACE>\AGENTS.md`
>
> 主要失真点：目录规范已与实际磁盘结构漂移（存在中英双份目录）


# 课程结构管理器

## 概述

负责维护本地课程目录结构的规范性，处理文件操作请求，并管理 git 存档。

## 标准目录结构

每门课程必须包含以下目录结构：

```
[CourseName]/
├── slides/                    # 课件（按 Week_XX 分类）
│   ├── Week_01/
│   ├── Week_02/
│   └── ...
├── homework/                  # 作业（按日期分类）
│   ├── 2026-09-15_Lab1/
│   │   ├── 作业详情.txt
│   │   ├── [作业附件]
│   │   └── code/             # 代码必须在这里
│   ├── 2026-09-22_HW2/
│   └── ...
├── reference/                 # 参考资料
├── media/                     # 视频、图片
├── project/                   # 大作业（空文件夹）
└── code/                      # 【禁止】不应存在
```

## 目录检查

### 检查脚本

```python
#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
课程目录结构检查工具
"""

import os
from pathlib import Path

STANDARD_STRUCTURE = {
    'slides': '课件目录',
    'homework': '作业目录', 
    'reference': '参考资料目录',
    'media': '媒体素材目录',
    'project': '大作业目录'
}

REQUIRED_SUBDIRS = {
    'slides': None,  # slides 下按 Week_XX 组织
    'homework': None,  # homework 下按 YYYY-MM-DD_作业名 组织
    'reference': None,
    'media': None,
    'project': None
}

PROHIBITED_NAMES = ['code', 'Code', 'CODE']  # 禁止的文件夹名

def check_course_structure(course_path):
    """检查课程目录结构"""
    results = {
        'missing': [],      # 缺失的目录
        'extra': [],       # 多余的目录
        'prohibited': [],  # 禁止的目录
        'ok': []           # 正常的目录
    }
    
    if not os.path.exists(course_path):
        return {'error': f'课程目录不存在: {course_path}'}
    
    # 获取当前子目录
    current_subdirs = set()
    for item in os.listdir(course_path):
        item_path = os.path.join(course_path, item)
        if os.path.isdir(item_path):
            current_subdirs.add(item)
    
    # 检查标准目录
    for std_name in STANDARD_STRUCTURE:
        if std_name not in current_subdirs:
            results['missing'].append(std_name)
        else:
            results['ok'].append(std_name)
    
    # 检查禁止的目录
    for item in current_subdirs:
        if item in PROHIBITED_NAMES:
            results['prohibited'].append(item)
    
    # 检查多余目录
    for item in current_subdirs:
        if item not in STANDARD_STRUCTURE and item not in PROHIBITED_NAMES:
            results['extra'].append(item)
    
    return results

def check_all_courses(root_path):
    """检查所有课程目录"""
    if not os.path.exists(root_path):
        return {'error': f'根目录不存在: {root_path}'}
    
    all_results = {}
    
    for course in os.listdir(root_path):
        course_path = os.path.join(root_path, course)
        if os.path.isdir(course_path):
            all_results[course] = check_course_structure(course_path)
    
    return all_results

def report_results(results):
    """生成报告"""
    output = []
    output.append("=" * 60)
    output.append("课程目录结构检查报告")
    output.append("=" * 60)
    
    for course, result in results.items():
        if 'error' in result:
            output.append(f"\n❌ {course}: {result['error']}")
            continue
            
        output.append(f"\n📚 {course}")
        
        if result['ok']:
            output.append(f"   ✓ 正常: {', '.join(result['ok'])}")
        
        if result['missing']:
            output.append(f"   ✗ 缺失: {', '.join(result['missing'])}")
        
        if result['extra']:
            output.append(f"   ⚠️ 多余: {', '.join(result['extra'])}")
        
        if result['prohibited']:
            output.append(f"   🚫 禁止: {', '.join(result['prohibited'])}")
    
    return '\n'.join(output)

# 使用
if __name__ == "__main__":
    root = r"<WORKSPACE>"
    results = check_all_courses(root)
    print(report_results(results))
```

### 执行检查

```powershell
cd <OPENCLAW_SJTU>\scripts
python check_course_structure.py
```

## 安全删除操作

### 删除确认流程

```
1. 列出将被删除的文件/文件夹
2. 显示影响范围
3. 询问是否创建 git 存档
4. 用户确认
5. 执行删除
6. 报告结果
```

### 删除确认模板

```
⚠️ 即将执行删除操作
========================
操作: 删除文件夹
路径: <WORKSPACE>\生物统计方法\slides\Week_01
影响: 将删除 5 个文件

建议: 在执行前创建 git 存档快照

是否继续? (y/n)
```

### Git 存档命令

```bash
cd "<WORKSPACE>"

# 创建存档快照
git add -A
git commit -m "[自动存档] 删除 Week_01 - $(date +%Y%m%d)"

# 或创建带描述的存档
git add -A
git commit -m "[存档] 操作描述
- 删除: Week_01
- 原因: 重复文件
- 日期: $(date +%Y-%m-%d)"
```

## 文件移动与重命名

### 移动确认模板

```
⚠️ 即将执行移动操作
========================
操作: 移动文件
源路径: <WORKSPACE>\生物统计方法\slides\Week_01\old.pdf
目标路径: <WORKSPACE>\生物统计方法\reference\old.pdf

建议: 在执行前创建 git 存档快照

是否继续? (y/n)
```

### 重命名确认模板

```
⚠️ 即将执行重命名操作
========================
操作: 重命名文件夹
原名: Week_01
新名: Week_01_backup

建议: 在执行前创建 git 存档快照

是否继续? (y/n)
```

## 批量操作

### 批量删除示例

```python
def batch_delete_confirm(file_list):
    """批量删除确认"""
    print(f"\n⚠️ 即将删除 {len(file_list)} 个项目:")
    for f in file_list:
        print(f"  - {f}")
    
    response = input("\n是否创建 git 存档后再删除? (y/n): ")
    if response.lower() == 'y':
        create_archive("批量删除存档")
    
    response = input("确认删除? (y/n): ")
    if response.lower() == 'y':
        for f in file_list:
            if os.path.isfile(f):
                os.remove(f)
            elif os.path.isdir(f):
                shutil.rmtree(f)
        print("删除完成")
```

## 目录整理

### 整理脚本

```python
def organize_homework(homework_path):
    """整理作业目录，确保 code/ 子文件夹存在"""
    for item in os.listdir(homework_path):
        item_path = os.path.join(homework_path, item)
        
        if not os.path.isdir(item_path):
            continue
        
        # 检查是否有 code 子目录
        code_path = os.path.join(item_path, 'code')
        if not os.path.exists(code_path):
            print(f"创建缺失的 code/ 目录: {item_path}/code/")
            os.makedirs(code_path, exist_ok=True)
        
        # 检查是否有作业详情
        details_path = os.path.join(item_path, '作业详情.txt')
        if not os.path.exists(details_path):
            print(f"⚠️ 缺失作业详情: {item_path}")
```

## Git 集成

### 初始化 Git 仓库（如需要）

```bash
cd "<WORKSPACE>"
git init
git add .gitignore  # 添加 .gitignore
git add -A
git commit -m "Initial commit: 课程资料库"
```

### .gitignore 示例

```
# 临时文件
*.tmp
*.cache
__pycache__/
*.pyc

# 系统文件
.DS_Store
Thumbs.db

# 大文件（可选）
*.zip
*.mp4
*.pdf  # 如果不想跟踪 PDF
```

## 注意事项

1. **必须确认**: 所有删除、移动、重命名操作必须用户确认
2. **建议存档**: 重大操作前必须提示创建 git 存档
3. **code/ 位置**: 代码必须放在 `homework/YYYY-MM-DD_作业名/code/`
4. **project/ 必须存在**: 每门课程必须有空的 `project/` 文件夹
5. **禁止 code/ 根目录**: 不允许 `课程名/code/` 结构
