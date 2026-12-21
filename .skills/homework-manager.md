---
name: homework-manager
version: 2.0.0
description: |
  作业管理器 - 作业提交、格式检查、代码验证
  功能：作业提交、代码语法检查、格式验证、DDL 追踪
  触发场景:
  (1) "提交作业"、"上传作业"
  (2) "检查作业格式"、"验证代码"
  (3) "查看未交作业"、"DDL 提醒"
  触发词: 提交, 上传, 作业, DDL, 截止, 格式, 代码检查, submit, homework
---

> ⚠️ **已废弃 — 2026-09-21**
>
> 本文件与真实工具链已漂移，**请勿据以执行**，保留仅为历史参考。
> 操作权威 → `<WORKSPACE>\AGENTS.md`
>
> 主要失真点：基于已消失的 `sync_courses.py` CLI


# 作业管理器

## 概述

负责作业的提交前验证、格式检查和实际提交。

## 作业提交流程

```
1. 确认作业信息
   ├── 课程名称/ID
   ├── 作业名称/ID
   └── 截止日期

2. 收集本地文件
   ├── 主要文件（报告/代码）
   └── 附件（如有）

3. 验证文件（调用 file-validator）
   ├── 文件头验证
   ├── 文件大小检查
   └── 代码语法检查

4. 确认提交
   ├── 显示将提交的文件列表
   └── 用户确认

5. 执行提交
   └── 调用 Canvas API

6. 确认结果
   └── 报告提交状态
```

## API 调用

### 获取作业列表

```python
from canvas_api import list_assignments, get_assignment

# 获取课程所有作业
assignments = list_assignments(course_id)

# 获取单个作业详情
assignment = get_assignment(course_id, assignment_id)
```

### 提交作业

```python
from canvas_api import submit_assignment

# 提交单个文件
result = submit_assignment(
    course_id=93512,
    assignment_id=12345,
    file_paths=["C:/path/to/report.pdf"]
)

# 提交多个文件
result = submit_assignment(
    course_id=93512,
    assignment_id=12345,
    file_paths=[
        "C:/path/to/report.pdf",
        "C:/path/to/code.py"
    ]
)
```

## 格式要求检查

### 通用要求

| 检查项 | 要求 | 验证方法 |
|--------|------|----------|
| 文件存在 | 必须存在 | `os.path.exists()` |
| 文件大小 | > 0 且 < 50MB | `os.path.getsize()` |
| 扩展名 | 符合要求 | 检查 `allowed_extensions` |
| 编码 | UTF-8（文本文件） | 读取验证 |

### 代码文件额外检查

**Python (.py)**
```python
import py_compile

def check_python_syntax(filepath):
    """检查 Python 文件语法"""
    try:
        py_compile.compile(filepath, doraise=True)
        return True, "语法正确"
    except py_compile.PyCompileError as e:
        return False, f"语法错误: {str(e)}"
```

**R (.R)**
```bash
Rscript -e "source('script.R', echo=TRUE)" 2>&1
```

**Jupyter Notebook (.ipynb)**
```python
import json

def check_ipynb_syntax(filepath):
    """检查 Notebook 语法"""
    with open(filepath, 'r', encoding='utf-8') as f:
        nb = json.load(f)
    
    # 检查是否有代码单元
    code_cells = [c for c in nb.get('cells', []) if c['cell_type'] == 'code']
    if not code_cells:
        return False, "Notebook 无代码单元"
    
    return True, f"包含 {len(code_cells)} 个代码单元"
```

### Office 文件检查

```python
import zipfile

def check_office_file(filepath):
    """检查 Office 文件完整性"""
    try:
        with zipfile.ZipFile(filepath, 'r') as zf:
            # docx 需要
            if filepath.endswith('.docx'):
                assert 'word/document.xml' in zf.namelist()
            # pptx 需要
            elif filepath.endswith('.pptx'):
                assert 'ppt/presentation.xml' in zf.namelist()
            # xlsx 需要
            elif filepath.endswith('.xlsx'):
                assert 'xl/workbook.xml' in zf.namelist()
        return True, "Office 文件结构正确"
    except Exception as e:
        return False, f"文件损坏: {e}"
```

## DDL 查询

### 查看未交作业

> **v3 API 改动**：旧版 `get_semester_ddl_summary()` 已废弃，改用 `get_all_upcoming_ddls()`

```python
from canvas_api import get_all_upcoming_ddls
from datetime import datetime, timezone, timedelta

ddls = get_all_upcoming_ddls()
TZ_SH = timezone(timedelta(hours=8))
now = datetime.now(TZ_SH)

print("=== 本学期作业总览 ===")
print(f"总数: {len(ddls)}")
print(f"已交: {sum(1 for d in ddls if d['submitted'])}")
print(f"未交: {sum(1 for d in ddls if not d['submitted'])}")

print("\n=== 未交作业列表 ===")
for ddl in ddls:
    if not ddl['submitted']:
        due_dt = datetime.fromisoformat(ddl['due_at'].replace('Z', '+00:00')).astimezone(TZ_SH)
        status = "⚠️ 逾期" if due_dt < now else "📅 待交"
        print(f"{status} [{ddl['course']}] {ddl['assignment']}")
        print(f"   截止: {ddl['due_local']}")
        print(f"   ID: {ddl['course_id']}/{ddl['assignment_id']}")
```

### 获取即将到期作业

```python
from canvas_api import get_all_upcoming_ddls
from datetime import datetime, timezone, timedelta

ddls = get_all_upcoming_ddls()
TZ_SH = timezone(timedelta(hours=8))
now = datetime.now(TZ_SH)
week_later = now + timedelta(days=7)

print("=== 未来7天到期 ===")
for ddl in ddls:
    due_dt = datetime.fromisoformat(ddl['due_at'].replace('Z', '+00:00')).astimezone(TZ_SH)
    if now <= due_dt <= week_later:
        print(f"[{ddl['course']}] {ddl['assignment']} → {ddl['due_local']}")
```

## 代码验证脚本

创建 `homework-validator.py` 用于批量验证作业代码：

```python
#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
作业代码验证工具
验证指定目录下所有代码文件的语法
"""

import os
import sys
import py_compile
import argparse
from pathlib import Path

def validate_python(filepath):
    """验证 Python 文件"""
    try:
        py_compile.compile(filepath, doraise=True)
        return True, "✓ Python 语法正确"
    except py_compile.PyCompileError as e:
        return False, f"✗ Python 语法错误: {e.error}"

def validate_directory(dir_path):
    """验证目录下所有代码文件"""
    results = {"valid": [], "invalid": []}
    
    extensions = ['.py', '.R', '.ipynb']
    
    for root, dirs, files in os.walk(dir_path):
        # 跳过 code/ 目录
        if 'code' in root.split(os.sep):
            continue
            
        for f in files:
            ext = os.path.splitext(f)[1].lower()
            if ext not in extensions:
                continue
            
            filepath = os.path.join(root, f)
            
            if ext == '.py':
                success, msg = validate_python(filepath)
                if success:
                    results["valid"].append(filepath)
                else:
                    results["invalid"].append((filepath, msg))
            else:
                # 其他类型暂时跳过
                pass
    
    return results

def main():
    parser = argparse.ArgumentParser(description='作业代码验证工具')
    parser.add_argument('path', help='要验证的目录或文件路径')
    args = parser.parse_args()
    
    path = args.path
    
    if os.path.isfile(path):
        if path.endswith('.py'):
            success, msg = validate_python(path)
            print(msg)
            sys.exit(0 if success else 1)
    else:
        results = validate_directory(path)
        
        print(f"\n=== 验证结果 ===")
        print(f"有效: {len(results['valid'])}")
        print(f"无效: {len(results['invalid'])}")
        
        if results["invalid"]:
            print(f"\n=== 无效文件 ===")
            for path, msg in results["invalid"]:
                print(f"{path}")
                print(f"  {msg}")
            sys.exit(1)
        
        print(f"\n✓ 所有代码文件验证通过")
        sys.exit(0)

if __name__ == "__main__":
    main()
```

## 使用示例

### 验证作业代码

```powershell
cd <OPENCLAW_SJTU>\scripts
python homework-validator.py "<WORKSPACE>\生物统计方法\homework\2026-09-15_Lab1\code"
```

### 提交作业前检查

```python
# 1. 收集要提交的文件
files = [
    "<WORKSPACE>/生物统计方法/homework/2026-09-15_Lab1/report.pdf",
    "<WORKSPACE>/生物统计方法/homework/2026-09-15_Lab1/code/solution.py"
]

# 2. 验证每个文件
from file_validator import validate_file

all_valid = True
for f in files:
    success, msg = validate_file(f)
    if not success:
        print(f"✗ {f}: {msg}")
        all_valid = False
    else:
        print(f"✓ {f}: {msg}")

if all_valid:
    # 3. 提交
    from canvas_api import submit_assignment
    submit_assignment(93513, 12345, files)
else:
    print("存在无效文件，请检查后重试")
```

## 注意事项

1. **提交前必须验证**: 不验证不得提交
2. **检查截止日期**: 确认作业未过期
3. **代码必须无语法错误**: 有语法错误的代码不得提交
4. **文件大小限制**: 通常不超过 50MB
5. **格式必须正确**: 符合作业要求的格式
