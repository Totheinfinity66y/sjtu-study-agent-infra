# 导入与导出

来源：`importing_data.htm`、`including_data_and_info_constants_in_the_script_file.htm`、
`exporting_data_results_or_info_tables.htm`、`exporting_a_graph_or_layout.htm`、
`writing_to_text_files.htm`；FAQ 1648；本机实测。

---

## 1. 导入文本数据

```
Import <"filename">, <row>, <col>, <subcol>
```

- 省略文件名时，若处于 `ForEach` 文件循环，Prism 使用当前循环文件。
- 给文件名但**不带路径**时，使用 `SetPath` 目录。
- 起始位置：行 `0` = 列标题行，行 `1` = 第一条数据；列 `0` = X 列，列 `1` = 第一个 Y 列，列 `-1` = 行标题列。
- 无法导入子列标题。
- 格式：文本文件（制表符/逗号分隔）。具体识别规则由 Prism 的导入设置决定，脚本不介入。

官方示例（示例 1，批量导入）：

```
SetPath "c:\data\june21\"
OpenOutput results.txt
Table Text
Open dr.pzfx
ForEach dr*.txt
  Goto D
  ClearTable
  Import
  WTable "File name" %F
  Wtable "logEC50", 5, 1
  WTable "SE of logEC50", 11, 1
  Wtable "R2", 21, 1
Next
```

要点：`Import` 不带参数时自动取 `ForEach` 的当前文件；导出的第 5/11/21 行是模板里非线性回归结果页的固定位置。

## 2. 导入脚本内嵌数据

```
InsertData <row>, <col>, <subcol>
<Data>
1, 2, 4
5, 7, 9
</Data>
```

- 数据必须紧跟在 `InsertData` 之后，包在 `<Data>` 与 `</Data>` 之间。
- `</Data>` 之后继续执行后续命令。
- 数值用逗号分隔；每行一行数据。
- 适合“生成数据再分析”的场景：Python 直接把数据拼进 `.pzc`，不落中间文件。

`InsertDataLink` 是同功能的链接版，按 data object 的上左角定位。

## 3. 替换已有分析模板的数据（推荐工作流）

脚本不能建分析，所以标准流程是：

1. 打开一个含分析的模板：`Open "template.pzt"`
2. 定位数据表：`GoTo D,1`
3. 换数据：**优先 `InsertData` 原位覆盖**；`ClearTable` 在本机 8.0.2 上会把结果页
   的计算状态弄坏（之后再 `ExportTable` 必失败，即使已经重新填数）
4. Prism 自动重算链接的分析与图
5. 先导结果表并 `Save`，**另起一次运行**再导图（见 04-cli.md 第 10 节）
6. `ClearTable` 会保留链接、`DeleteAllDataSets` 会**切断**链接；但前者在本机不可用于“换数据”

三种换数方式的实测对比：

| 方式 | 结果 |
|---|---|
| `ClearTable` + `InsertData` | ❌ 结果页导出失败 |
| `ClearTable` + `Import "file"` | ⚠️ 成功过一次，但随后同形态脚本复现失败，不稳定 |
| 直接 `InsertData` 覆盖 | ✅ 三次连续成功，拟合参数正常更新 |

`InsertData` 原位覆盖的限制：模板行数多于新数据时，末尾会残留旧值。
要么把新数据补足到模板行数，要么为每种数据规模准备一个模板。

## 4. 导出数据 / 结果 / Info 表

```
ExportTable [filename] <ALL>
```

格式由扩展名决定：

| 扩展名 | 内容 |
|---|---|
| `.txt` | 制表符分隔 |
| `.csv` | 逗号分隔 |
| `.xml` | Prism XML |

- 数据表 / 结果表：整表导出当前 sheet。
- Info 表 + `.txt`：只导出 Notes，不含常量。
- Info 表 + `.xml`：常量与 Notes 都导出。
- 只导出 Info 常量：用 `WSheet`。
- 加 `ALL` 且为 XML：导出所有数据与 Info 表。

**结果页注意**：`GoTo R,1` 落到结果 sheet 的默认（上次查看的）标签，通常是 “Data” 视图，
导出的会是输入数据而不是参数表。要指定标签用 `GoTo R,1,V2` 之类（V 从 1 起）。

实测导出（结果页默认标签）：

```
[Agonist], M,No inhibitor,No inhibitor,No inhibitor,Inhibitor ,...
-10,0,3,2,3,5,4
```

即输入数据。参数表需切到对应的 V 标签。

## 5. 导出图像

### 分辨率与模式

- 分辨率只能是 `100 / 300 / 600 / 1200`，默认 300。
- PDF/EPS：`RGB`、`CMYK`、`Grayscale`。
- TIF：`RGBlow`、`RGBhi`、`CMYK`、`GRAY`、`MONO`；压缩 `compress`(PackBits) 或 `LZW`。
- `CLEAR` 去掉背景色。

### 实测代码模板（Prism 8.0.2）

```
GoTo G,1
ExportPNG "fig.png" 300
ExportTIF "fig.tif" 300 RGBhi LZW
ExportPDF "fig.pdf" RGB CLEAR
```

### 实测注意事项

| 写法 | 结果 |
|---|---|
| `ExportTIF "a.tif" 300` | ❌ 报错，Prism 停在 ERROR 对话框 |
| `ExportTIF "b.tif" 300 RGBhi` | ✅ 2.6 MB |
| `ExportTIF "c.tif" 300 CMYK LZW` | ✅ 143 KB |
| `ExportPNG "g.png" 300` | ✅ |
| 打开 `.pzt` 后直接 `GoTo G,1` + 导出 | ✅ 官方模板的图可直接导出 |

### 批量导出所有图

```
GoTo G
ForEachSheet
  ExportPNG "%S.png" 300
Next
```

`%S` 为当前 sheet 名；文件名中不能出现路径非法字符时需先改名。

## 6. 写文本文件

```
OpenOutput "summary.txt", CLEAR
WTitle
WText "file", %F
WCell 5, 1 ;
WCell 11, 1
CloseOutput
```

- `OpenOutput` 默认追加；`CLEAR` 清空。
- 行尾 `;` 加制表符接排，`&` 直接接排，都没有则换行。
- 数值格式由 Prism 显示设置决定，脚本不能改。

## 7. 结果表 vs 文本输出怎么选

| 需求 | 推荐 |
|---|---|
| 把某个统计量按批汇总成 CSV | `OpenOutput` + `Table CSV` + `WTable` |
| 导出整张结果表 | `GoTo R,x,Vy` + `ExportTable "x.csv"` |
| 只要几个单元格 | `WCell` / `WBlock` |
| 图 | `ExportPNG/TIF/PDF` |
| 给下游 Python 解析 | CSV + 固定列名（`WTable` 的第一个参数就是列名） |
