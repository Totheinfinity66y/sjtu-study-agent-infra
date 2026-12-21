# 模板：唯一能“带分析 + 带图”的载体

来源：官方 `templates.htm`、`templates_and_methods_files.htm`、`overview.htm`、
`althernatives_to_scripting.htm`、`exporting_a_graph_or_layout.htm`；本机实测。

---

## 1. 为什么必须有模板

官方原文（Overview of Prism scripts）：

> Prism scripts do not tell Prism how to analyze or graph your data. That is built-in to the
> Prism project (or template).

以及 `creating_new_sheets.htm`：

> You can't create new data tables, new analyses or new graphs in a script except by
> duplicating existing ones.

结论：脚本**只能换数据、重算、导出、保存**。分析类型、参数、图样式全部固化在工程/模板里。

## 2. 四种文件格式

| 扩展名 | 内容 | 能否当模板 |
|---|---|---|
| `.pzfx` | XML，**只有数据表 + Info**；实测无 `<Analysis>`、无 `<Graph>` 节点 | ❌ 不能 |
| `.pzt` | XML 模板，数据 + `<Template>` base64 压缩块（内含分析与图形） | ✅ 能 |
| `.pzf` | 二进制完整工程（数据 + 分析 + 图 + 布局） | ✅ 能 |
| `.pzm` | Method（数据表 + 链接的分析与图），供 Wand 使用 | ✅ 能 |

> 公开数据集常见的 `.pzfx` 看着“图很全”，其实图形与分析从未写进文件，换台机器打开只剩数据。

## 3. 官方模板库（已在本机安装包中找到）

Prism 9.2 的安装包 `InstallPrism9.msi` 内含官方模板：

```
Equations/                     方程库（.pzt，17 个）
Portfolio/Graphs to explore/   图库（37 个 .pzt）
Portfolio/Graphs with tutorials/ 教程图（12 个 .pzt）
SampleData/                    示例数据（.xml 导入文件 + 少量 .pzfx）
SampleScripts/                 官方示例脚本（2 个 .pzc）
```

合计 **67 个 `.pzt`**。用 `scripts/fetch_official_templates.py` 可把 MSI 静默解包到
`templates/official/`（不安装 Prism）。

### 实测兼容性

- Prism **8.0.2 能打开 Prism 9.2 生成的 `.pzt`**（打开、导图、导结果均通过）。
- 打开后 `GoTo G,1` 有图；`GoTo R,2` 是统计结果页。
- **版本墙**：Prism **9.5** 生成的工程（`.pzfx`/`.pzt`）Prism 8 只能"读"——
  原文件能打开、能导图，但只要文件有**任何字节改动**（哪怕只改一个数值、行列数不变），
  一律"打开失败"。9.2 及更早的没有这个问题，可以直接改 XML。
  → 挑官方模板时优先选 **9.2 时代**的文件（本机这套 MSI 正是 9.2.0.332）。
- 2026-12-09：本机已改为 **Prism 11.1.0**。它打开 9.2/9.5 模板均正常（9.5 可改写性**待核对**），
  原生工程扩展名为 `.prism`（8/9 的 `.pzf` 仍可读）。

### 使用约定（实测）

```python
shutil.copy2(template, os.path.join(workdir, "template.pzt"))
# SetPath(workdir) + Open("template.pzt")
```

- `Open` 不要用绝对路径（8.0.2 会“打开失败”），复制到工作目录后用相对名。
- 模板数据表形状固定；换数据用 `InsertData` 原位覆盖。
- **行数不匹配时必须先 `ClearTable 1,1`**：模板有 9 行、新数据只有 6 行时，只覆盖前 6 行会留下旧数据。
  正确写法是 `ClearTable 1,1` → `InsertData 1,1`（先清空再灌，实测导图正常）。
  不要用不带参数的 `ClearTable`：实测它会把列标题一起清掉，X 轴组标签和结果表表头都会消失。
  注意 `ClearTable` 之后**不要**直接 `ExportTable` 导结果页——那会失败；要么重新 `InsertData`，要么拆两次运行。
- 统计结果通常在 **R2**；R1 往往只是数据视图。

### 改模板里的列标题（纯文本替换，实测可行）

组名（Control / Treated…）是数据表的 `<Title>`，就是普通 XML 文本，可以直接改：

```python
s = open("Column scatter plot.pzt", encoding="utf-8").read()
s = s.replace("<Title>Treated</Title>", "<Title>H2O2</Title>")
s = s.replace("<Title>Treated\n+Antagonist</Title>", "<Title>H2O2+NAC</Title>")
open("ROS_template.pzt", "w", encoding="utf-8", newline="").write(s)
```

改完 Prism 8 照常打开。注意：

- 只能用 ASCII。`H₂O₂`（U+2082 下标）在导出图里会变成缺字方块；
  `±` 这类字符写进 `.pzc` 会让整段脚本被判 `无法识别的命令`。
- 不要用 ElementTree 重写（会把 `dt:` 前缀改成 `ns1:`，Prism 解析 `<Template>` 失败）。
- `<Template>` 块本身（图和分析）不能手改，官方也写着 Don't edit this part。

### 常用模板与适用场景

| 模板 | 用途 | 数据类型 |
|---|---|---|
| `Graphs to explore/Column scatter plot.pzt` | **柱散点（逐点+均值线+误差棒）**，OneWay 3 列 9/7/8 行 | Column |
| `Graphs to explore/Scatter plot with bars.pzt` | 柱 + 散点 | Column |
| `Graphs to explore/Box and whiskers graph.pzt` | 箱线图 | Column |
| `Graphs to explore/Before-after.pzt` | 配对前后 | Column（配对） |
| `Graphs to explore/Volcano plot.pzt` | 火山图 | Multiple variables |
| `Graphs to explore/XY Frequency distribution.pzt` | XY 频数分布 | XY |
| `Graphs with tutorials/Dose-response curves.pzt` | 剂量-反应（含非线性回归结果页） | XY，X 为 log 剂量，3 重复 |
| `Graphs to explore/Fitting only a selected range.pzt` | 选定区间拟合 | XY |
| `Graphs to explore/Left and right Y axes.pzt` | 双 Y 轴 | XY |
| `Graphs to explore/Combine graphs in layout.pzt` | 多图排版 | — |
| `Graphs with tutorials/Confidence bands.pzt` | 置信带 | XY |

完整清单见 `templates/catalog.json`（由 `fetch_official_templates.py --catalog` 生成/更新）。

## 4. 官方模板的实际结构（以 Dose-response curves 为例）

- 1 张 XY 数据表：X 为 11 个浓度，Y 两个组（No inhibitor / Inhibitor），各 3 个重复
- 分析：Sigmoidal 4PL（X is log(concentration)）
- 结果：**R1 = 数据视图**；**R2 = 拟合参数表**（Bottom/Top/LogIC50/HillSlope/IC50/Span、
  标准误、95% CI、R²、自由度）
- 图：1 张
- `GoTo R,1` 导出的是输入数据；`GoTo R,2` 才是统计结果

脚本换数据时必须**保持行列形状一致**（X 个数、Y 组数、重复数），否则分析可能报错或错位。

## 5. 自己建模板（一次性，图形界面）

官方路径（`templates.htm`）：

1. 建好数据表 → Analyze 建分析 → New Graph 建图；
2. `File > Save Special > Save Template`；
3. 选/建分类文件夹，命名，可写说明与同名 `.htm` 帮助文件。

Windows 存放位置：

```
C:\ProgramData\GraphPad Software\Prism\8.0\Templates\<分类>\
```

**Prism 8 便携版注意**：本机 `C:\ProgramData\GraphPad Software\Prism\8.0` 下的
`Samples`、`方程` 目录都是空的；便携版不注册模板目录，最稳妥的做法是把 `.pzt`
放在工程目录，脚本用 `Open "相对路径.pzt"` 打开。

## 6. 模板选择的硬规则

1. 分析的**类型**无法改：模板里是 t 检验，脚本就不可能变成 ANOVA。
2. 数据的**形状**无法改：行数可少可多（链接分析按列算），但组数/重复数变化可能导致结果页错位。
3. 图样式（配色、字体、误差条、坐标轴）只能通过模板或 `ApplyColorScheme`/标题/轴范围微调。
4. 需要新分析时：`DuplicateFamily` 复制一个近似模板，再在界面里改分析——脚本本身做不到。

## 7. 模板版本与兼容

- 高版本 Prism 保存的模板，低版本不一定能开；本机 8.0.2 打开 9.2 模板**实测可以**。
- 反向（8 存、11 开）通常可以。
- 模板里的 `<Template>` 是压缩 base64，官方明确写着 **Don't edit this part**，不要手工改。

## 8. 原生 Pairwise Comparisons 四星模板（Prism 11 实测）

交付物：

```
templates/custom/significance_4stars.prism
templates/custom/significance_4stars.png    # 600 dpi 预览
templates/custom/significance_4stars.svg
```

配置与结构：

- 基于官方 `Graphs to explore/Box and whiskers with asterisks.pzt`（Prism 9.2），在
  Prism 11.1.0 中打开、改数据、另存为 `.prism`。
- 分析：One-way ANOVA → Dunnett（Control vs. all）。
- `analyses/<uid>/parameters.json` 中的
  `"pValueStyle": {"type": "P_VALUE_STYLE_GP", "decimalDigitCount": 6}`，
  即 **GraphPad Style**（ns / * / ** / *** / ****），不是 APA/NEJM。
- 分析 sheet 的 `pairwiseComparisonsDataUid` 指向原生对象；对象本体在
  `graphs/<uid>/data.bin`（magic `PCFFGRA4`），比较标签在 `misc/<pairwiseUid>.bin`。
- 验证数据（Drug A 列整体 −1.5）：`Adjusted P Value < 0.0001`、`Summary = ****`，
  图上括号显示 `****`（见 PNG）。

`.prism` 本质是 ZIP：`document.json` + `data/` + `analyses/<uid>/{parameters,sheet}.json`
+ `results.json` + `graphs/<uid>/data.bin` + `misc/`。可以解包审计，但不要手改二进制对象。

关键坑：

1. **脚本 `InsertData` / `Import` 会弄丢原生 Pairwise 对象**：graph `data.bin`
   从 27030 字节缩到 23475 字节，图上标注消失；`ClearTable` 同样。脚本换数据后
   不能靠菜单 `Insert > Pairwise Comparisons` 可靠重建——该菜单只打开格式化对话框，
   不创建对象。
2. 要保留对象，只能在 GUI 里**原位改单元格**：数据页的 `TENClass` 是单元格编辑器。
   `WM_SETTEXT` 只改窗口文字、不进编辑器缓冲；必须用 `WM_CHAR` 逐字符输入，
   再 `VK_RETURN` 提交并下移一行；`VK_TAB` 右移一列后再输入。保存后对象仍在，
   并按新数据重算。
3. 四星阈值：GraphPad style 的 `****` 对应 **P ≤ 0.0001**；Dunnett 调整 P 在结果表
   显示为 `<0.0001`。
4. **P 极端小（q≈18，P<1e-10）时 Prism 11 可能整个括号都不画**；把差异控制在
   刚过 0.0001 阈值附近（本例 q≈4.68）可稳定显示 `****`。这不是对象丢失——
   `data.bin` 仍有对象，结果表仍是 `****`。
5. 验证“非静态文本”：交付的 `.prism` 解包后**没有任何 `***` / `****` 字面量**，
   但导出的 PNG/SVG 显示 `****`；把同一模板改回不显著时标注变为 `ns`
   （实测 `***` → `ns`）。星号由分析结果实时计算。

重导出预览：

```python
from pzc_builder import Pzc
s = (Pzc().set_path(work).open("significance_4stars.prism")
     .goto("G", 1).export_graph("significance_4stars.png", kind="PNG", resolution=600, clear=True)
     .goto("G", 1).export_graph("significance_4stars.svg", kind="SVG", clear=True).close())
```
