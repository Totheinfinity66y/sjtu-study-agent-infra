---
name: file-validator
version: 2.0.0
description: |
  文件验证器 - 验证下载文件的完整性和可读性
  功能：文件头验证、语法检查、完整性检测
  触发场景:
  (1) 下载完成后验证文件
  (2) 提交作业前检查代码
  (3) 批量验证目录内所有文件
  触发词: 验证, 检查, 语法, 完整, validate, verify, check
---

> ⚠️ **已废弃 — 2026-09-21**
>
> 本文件与真实工具链已漂移，**请勿据以执行**，保留仅为历史参考。
> 操作权威 → `<WORKSPACE>\AGENTS.md`
>
> 主要失真点：校验逻辑本身仍有效，但调用入口已变


# 文件验证器

## 概述

所有从 Canvas 下载的文件必须通过验证才能报告为"下载成功"。本技能提供统一的验证接口。

## 验证类型

### 1. 文件头验证 (Magic Bytes)

检查文件是否以正确的文件头开始：

| 文件类型 | 扩展名 | 正确文件头 | 十六进制 |
|----------|--------|------------|----------|
| PDF | `.pdf` | `%PDF-` | `25 50 44 46 2D` |
| ZIP/Office | `.docx/.pptx/.xlsx/.zip` | `PK\x03\x04` | `50 4B 03 04` |
| PNG 图片 | `.png` | `\x89PNG\r\n\x1a\n` | `89 50 4E 47 0D 0A 1A 0A` |
| JPEG 图片 | `.jpg/.jpeg` | `\xff\xd8\xff` | `FF D8 FF` |
| GIF 图片 | `.gif` | `GIF87a/GIF89a` | `47 49 46 38 37/39` |
| BMP 图片 | `.bmp` | `BM` | `42 4D` |
| MP4 视频 | `.mp4` | `ftyp` 或 `mdat` | - |

### 2. 文件大小验证

- 文件大小必须 > 0 字节
- 可选：检查是否超过合理大小阈值（默认 100MB）

### 3. 代码语法验证

代码文件需要额外验证语法：

**Python (.py)**
```python
import py_compile
try:
    py_compile.compile(filepath, doraise=True)
    return True, "Python 语法正确"
except py_compile.PyCompileError as e:
    return False, f"Python 语法错误: {e}"
```

**R 语言 (.R)**
```bash
Rscript -e "tryCatch(library('base'), error=function(e) stop(e))" 
# 然后用 lintr 检查语法
```

**Jupyter Notebook (.ipynb)**
```python
import json
with open(filepath, 'r', encoding='utf-8') as f:
    nb = json.load(f)
# 检查 cells 是否可解析
```

### 4. Office 文件结构验证

`.docx/.pptx/.xlsx` 文件是 ZIP 格式：
```python
import zipfile
try:
    with zipfile.ZipFile(filepath, 'r') as zf:
        # 检查必要文件存在
        names = zf.namelist()
        assert 'word/document.xml' in names  # docx
        # 或 assert '[Content_Types].xml' in names
    return True, "Office 文件结构正确"
except:
    return False, "Office 文件损坏"
```

## Python 验证函数

```python
def validate_file(filepath, max_size_mb=100):
    """
    验证文件完整性
    
    Args:
        filepath: 文件路径
        max_size_mb: 最大允许大小(MB)
    
    Returns:
        (success: bool, message: str)
    """
    
    # 1. 检查文件存在
    if not os.path.exists(filepath):
        return False, "文件不存在"
    
    # 2. 检查文件大小
    size_mb = os.path.getsize(filepath) / (1024 * 1024)
    if size_mb == 0:
        return False, "文件为空"
    if size_mb > max_size_mb:
        return False, f"文件过大 ({size_mb:.1f}MB)"
    
    # 3. 检查文件头
    ext = os.path.splitext(filepath)[1].lower()
    
    try:
        with open(filepath, 'rb') as f:
            header = f.read(12)
        
        if ext == '.pdf':
            if not header.startswith(b'%PDF-'):
                return False, "PDF 文件头损坏"
        
        elif ext in ['.docx', '.pptx', '.xlsx']:
            if not header.startswith(b'PK\x03\x04'):
                return False, f"{ext} 文件头损坏"
        
        elif ext == '.png':
            if not header.startswith(b'\x89PNG\r\n\x1a\n'):
                return False, "PNG 文件头损坏"
        
        elif ext in ['.jpg', '.jpeg']:
            if not header.startswith(b'\xff\xd8\xff'):
                return False, "JPEG 文件头损坏"
        
        elif ext == '.mp4':
            if b'ftyp' not in header and b'mdat' not in header:
                return False, "MP4 文件格式可能损坏"
        
        return True, f"OK ({size_mb:.1f}MB)"
    
    except Exception as e:
        return False, f"读取文件失败: {str(e)}"
```

## 使用场景

### 场景 1: 验证下载的文件

```python
from file_validator import validate_file

success, msg = validate_file("<WORKSPACE>/生物统计方法/slides/Week_01/Lecture.pdf")
if success:
    print(f"✓ 文件有效: {msg}")
else:
    print(f"✗ 验证失败: {msg}")
    # 删除损坏的文件
    os.remove("<WORKSPACE>/生物统计方法/slides/Week_01/Lecture.pdf")
```

### 场景 2: 批量验证目录

```python
import os
from file_validator import validate_file

def validate_directory(dir_path):
    """验证目录下所有文件"""
    results = {"valid": [], "invalid": []}
    
    for root, dirs, files in os.walk(dir_path):
        for f in files:
            filepath = os.path.join(root, f)
            success, msg = validate_file(filepath)
            
            if success:
                results["valid"].append(filepath)
            else:
                results["invalid"].append((filepath, msg))
    
    return results

# 使用
results = validate_directory(r"<WORKSPACE>\生物统计方法")
print(f"有效: {len(results['valid'])}, 无效: {len(results['invalid'])}")
for path, msg in results["invalid"]:
    print(f"  ✗ {path}: {msg}")
```

### 场景 3: 验证代码文件语法

```python
import py_compile
import subprocess

def validate_code_file(filepath):
    """验证代码文件语法"""
    ext = os.path.splitext(filepath)[1].lower()
    
    if ext == '.py':
        try:
            py_compile.compile(filepath, doraise=True)
            return True, "Python 语法正确"
        except py_compile.PyCompileError as e:
            return False, f"Python 语法错误: {e}"
    
    elif ext == '.R':
        result = subprocess.run(
            ['Rscript', '-e', f'source("{filepath}")'],
            capture_output=True, text=True
        )
        if result.returncode == 0:
            return True, "R 语法正确"
        else:
            return False, f"R 语法错误: {result.stderr}"
    
    elif ext == '.ipynb':
        import json
        with open(filepath, 'r', encoding='utf-8') as f:
            try:
                nb = json.load(f)
                return True, "Jupyter Notebook 格式正确"
            except json.JSONDecodeError:
                return False, "Notebook JSON 格式错误"
    
    return True, "无需验证"
```

## 验证失败处理

1. **记录日志**: 记录验证失败的文件和原因
2. **删除损坏文件**: 删除无法修复的损坏文件
3. **报告用户**: 告知用户哪些文件验证失败
4. **建议重试**: 询问是否重新下载损坏的文件

## 集成到同步流程

在 `sync_courses.py` 中，验证集成在下载后立即执行：

```python
# 下载后
success, err = download_with_retry(url, save_path)
if success:
    # 立即验证
    valid, msg = validate_file(save_path)
    if valid:
        ok(f"下载并验证成功: {filename}")
    else:
        warn(f"下载成功但验证失败: {filename} - {msg}")
        os.remove(save_path)  # 删除损坏文件
else:
    error(f"下载失败: {filename} - {err}")
```

## 注意事项

1. **不要跳过验证**: 所有文件必须验证后才能标记为成功
2. **记录验证结果**: 保留验证日志用于排查问题
3. **清理损坏文件**: 验证失败的文件应及时删除
4. **区分文件类型**: 不同类型文件使用不同验证规则
