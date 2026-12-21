# 模板目录

## official/ —— 官方模板库

来源：GraphPad Prism 9.2 官方安装包（`InstallPrism9.msi`）里的 `Portfolio/` 与 `Equations/`，
共 **67 个 `.pzt`**。本机 Prism 8.0.2 实测可直接打开、导图、导结果。

这些文件**不提交到 Git**（体积 ~29 MB，且属于 GraphPad 版权文件），
用下面的命令从安装包解出：

```bash
python scripts/fetch_official_templates.py --msi "D:\...\InstallPrism9.msi"
python scripts/fetch_official_templates.py --list
```

也可以对已经解包过的目录运行 `--from-dir`。脚本不会安装 Prism，只做 `msiexec /a` 行政解包。

`catalog.json` 记录每个模板的名称、分类、大小、sha256 与相对路径，可安全提交。

## 常用模板

| 模板 | 分析 | 数据形状 |
|---|---|---|
| `Graphs with tutorials/Dose-response curves.pzt` | 4PL 剂量-反应（R2 有 LogIC50/HillSlope/IC50/95%CI/R²） | XY，11 行，2 组 × 3 重复 |
| `Graphs to explore/Scatter plot with bars.pzt` | 无统计，只有图 | Column |
| `Graphs to explore/Box and whiskers graph.pzt` | 无统计，只有图 | Column |
| `Graphs to explore/Before-after.pzt` | 无统计，只有图 | Column（配对） |
| `Graphs to explore/Volcano plot.pzt` | 无统计，只有图 | Multiple variables |
| `Graphs to explore/Combine graphs in layout.pzt` | 无统计，只有布局 | — |

> 大多数 `Portfolio/Graphs to explore/` 模板是**纯图**，不含分析结果页；
> 需要统计时优先选 `Graphs with tutorials/` 里带拟合/检验的模板，或自己做模板。

## 自制模板

1. Prism 里建数据表 → Analyze 建分析 → New Graph 建图；
2. `File > Save Special > Save Template`；
3. 把 `.pzt` 复制到本目录或工程目录（脚本用相对名打开）。

模板定死了分析类型、参数、图样式与数据形状。脚本只能换数值，不能换分析。

## 使用模板的脚本约定

```python
shutil.copy2(template, os.path.join(workdir, "template.pzt"))
# 然后 SetPath(workdir) + Open("template.pzt")
```

不要用绝对路径 `Open`（8.0.2 实测会失败）。
