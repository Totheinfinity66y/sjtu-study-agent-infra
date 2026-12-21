# 脚本命令参考（按功能分类）

来源：官方 FAQ 1648 的完整命令表 + 用户指南 Scripts 章节逐条说明。
参数记号沿用官方：`[必填]`、`<可选>`、全大写为照写关键字。

> 所有命令名大小写不敏感。命令之间用空格或逗号分隔均可。
> 标 **9+** 的命令在 Prism 8 用户指南第 21 章中不存在，请视为 Prism 9 及以上。
> 标 **实测** 的是本机 Prism 8.0.2 跑出来的结论。

---

## 1. 项目导航（General）

| 命令 | 语法 | 说明 |
|---|---|---|
| `GoTo` | `GoTo [section], [sheet#], V[tab#]` | section 取 `D/I/R/G/L`；sheet 从 1 起；`+`/`-` 表示下一个/上一个 sheet。 |
| `RecalcAll` | `RecalcAll` | 打开旧版“大格式”文件后强制重算全部结果。 |
| `SetProjectName` | `SetProjectName ["new name"]` | 改项目名（下次 Save 时生效）。 |
| `SetSheetTitle` | `SetSheetTitle [new_name] <K>` | 重命名当前 sheet；给 `K` 时保留原名前 K 个字符。 |
| `SetScriptDialogTitle` | `SetScriptDialogTitle ["dialog title"]` | 改脚本运行时对话框标题。 |
| `SetInfo` | `SetInfo ["value"] [rownumber] <position>` | 改 Info 常量。position：`0` 名称、`1` 值（默认）、`2` 追加备注（忽略行号）。 |
| `SetValueToInfo` | `SetValueToInfo [infotable#] [inforow#] [datarow] [datacol] <datasubcol>` | 把当前表某单元格的值写入指定 Info 表。需先用 `GoTo` 定位来源表。 |
| `Print` | `Print` | 打印当前 sheet。 |
| `Beep` | `Beep` | 响一声（脚本结束提示）。 |
| `CreateLog` | `CreateLog` | 从文件运行脚本时，把每步日志写到「脚本同名 .log」；从 Prism 脚本对话框运行时日志总是生成，此命令被忽略。 |
| `CloseScriptDialog` | `CloseScriptDialog` | 关闭脚本对话框。 |
| `Exit` | `Exit` | 关闭所有打开文件（不保存、不提示）并退出 Prism。**仅 Windows**。 |

示例（官方）：

```
SetInfo 5.3, 3
Setinfo "Experimenter", 3, 0
Setinfo "Dennis", 3, 1
Setinfo "Notebook 2007H, page 304", 1, 2
SetValueToInfo 2, 4, 14, 0
```

---

## 2. 文件操作（Files）

| 命令 | 语法 | 说明 |
|---|---|---|
| `SetPath` | `SetPath ["drive and folder path"]` | 之后所有读写文件的默认目录。支持 UNC：`\\LabServer\DDrive\PrismFiles`。 |
| `Open` | `Open ["Prism filename"]` | 打开 `.pzf/.pzfx/.pzt/.pzm`。**只打开一个文件，不会自动取循环里的下一个**；要循环需写 `Open %F.PZFX`。 |
| `Save` | `Save <"filename">` | 省略文件名 = 原地保存；带名 = 另存。按扩展名决定 `.pzf` 或 `.pzfx`。 |
| `Close` | `Close` | 关闭当前文件，**不保存**。关掉所有文件后脚本结束 Prism 会自动退出。 |
| `OpenOutput` | `OpenOutput ["filename"] <CLEAR> <"delimiter">` | 打开/创建文本输出文件；已存在则追加，给 `CLEAR` 先清空；默认制表符分隔。 |
| `CloseOutput` | `CloseOutput` | 关闭输出文件。 |
| `ExportTable` | `ExportTable [filename] <ALL>` | 导出当前数据/结果/Info 表，格式由扩展名决定（见 03）。 |

要点（官方）：

- `Close` 前必须 `Save`，否则改动丢失。
- `Open` 已打开过的文件即切回该文件。
- 未给 `SetPath` 时，`Open` 去临时文件夹找；`OpenOutput` 去脚本所在目录找。

---

## 3. 数据表（Data tables）

| 命令 | 语法 | 说明 |
|---|---|---|
| `SetYReplicates` | `SetYReplicates [#]` | 改 Y 子列（replicate）数量。**唯一**能改表结构的脚本命令；不能改其他结构或小数位数。 |
| `ClearTable` | `ClearTable <row>, <col>, <subcol>` | 清空指定单元格**左上方向**（含该格）的所有数据；保留与分析和图的链接。无参数时清空整表（官方示例如此用），但**实测会把列标题一并清掉**——图上的 X 轴组标签和结果表表头随之消失；换数据请用 `ClearTable 1, 1`。 |
| `DeleteAllDataSets` | `DeleteAllDataSets <CLEAR>` | 删除全部数据**及**与分析和图的链接。 |
| `DuplicateDataTable` | `DuplicateDataTable <CLEAR>` | 复制当前数据表（只得到数据表，不含分析/图）。 |
| `DuplicateFamily` | `DuplicateFamily [prepend_text] <CLEAR>` | 复制整个 family（数据表 + 联动分析 + 图）。`prepend_text` 可用 `%F`。 |
| `Import` | `Import <"filename">, <row>, <col>, <subcol>` | 从文本文件导入数据。循环中省略文件名则用当前文件。 |
| `ImportLink` | `ImportLink <"filename">, <row>, <col>, <subcol>` | 按已存的 data object 设置（筛选/重排）替换链接数据。 |
| `InsertData` | `InsertData <row>, <col>, <subcol>` | 导入脚本内 `<Data>…</Data>` 之间的数据。 |
| `InsertDataLink` | `InsertDataLink <row>, <col>, <subcol>` | `InsertData` 的链接版，按 data object 布局导入。 |
| `Copy` | `Copy [#rows] [#columns] [first row] [first col] <first subcol>` | 复制区域到剪贴板；无参数复制整表。`#columns` 把子列计算在内。 |
| `Paste` | `Paste [first row] [first col] <first subcol>` | 从剪贴板粘贴；无参数从插入点粘贴整表。 |

`InsertData` 写法（官方）：

```
InsertData 1, 1, 1
<Data>
1, 2, 4
5, 7, 9
</Data>
```

数值分隔符为逗号；每一行是一行数据；`<Data>` 内不能有命令。

---

## 4. 图形（Graphs）

| 命令 | 语法 | 说明 |
|---|---|---|
| `ApplyColorScheme` | `ApplyColorScheme ["scheme name"]` | 应用 Prism 中已存在的配色方案。 |
| `SetAxisTitle` | `SetAxisTitle [X Y Y2] ["new title"]` | 改轴标题，仅纯文本；`%` 写 `%%`。 |
| `SetGraphTitle` | `SetGraphTitle ["new title"]` | 改图标题。 |
| `SetAxisLimits` | `SetAxisLimits [X Y Y2] <segment #> [Top/Bottom/Interval] [value]` | 每次只改一项。 |
| `CreateLayout` | `CreateLayout [#rows] [#columns] <orientation> <#StartingGraphIndex> <#Graphs>` | 新建布局；orientation 为 `portrait`/`landscape`。 |
| `Print` | `Print` | 打印当前图/布局。 |

轴分段写法（官方示例，注意 `segment` 关键字不可省）：

```
SetAxisLimits Y top 200
SetAxisLimits Y bottom 100
SetAxisLimits Y interval 10
SetAxisLimits Y segment 0 top 200
```

改完图后联动布局不会自动刷新，官方给的刷新脚本：

```
GoTo L
ForEachSheet
Next
```

---

## 5. 导出图像（Exporting graphs / layouts）

| 命令 | 语法 | 平台 |
|---|---|---|
| `ExportWMF` | `ExportWMF [filename] <CLEAR>` | Windows |
| `ExportEMF` | `ExportEMF [filename] <CLEAR>` | Windows |
| `ExportBMP` | `ExportBMP [filename] <mode> <resolution>` | 全平台 |
| `ExportPNG` | `ExportPNG [filename] <resolution> <CLEAR>` | 全平台 |
| `ExportJPG` | `ExportJPG [filename] <mode> <resolution>` | 全平台 |
| `ExportTIF` | `ExportTIF [filename] <resolution> <mode> <compress or LZW> <CLEAR>` | 全平台 |
| `ExportEPS` | `ExportEPS [filename] <mode> <CLEAR> <nofonts>` | 全平台 |
| `ExportPDF` | `ExportPDF [filename] <mode> <CLEAR>` | 全平台 |
| `ExportAllPDF` | `ExportAllPDF [filename] <mode> <CLEAR>` | 全平台 |
| `ExportSVG` | `ExportSVG [filename] <CLEAR>` | **9+** / 全平台 |
| `Copy` | `Copy` | 复制当前图到剪贴板 |
| `SendToWord` | `SendToWord` | 发送到 Word |
| `SendToPP` | `SendToPP` | 发送到 PowerPoint |

参数取值（官方）：

- **resolution**：只允许 `100`、`300`、`600`、`1200`，默认 300 dpi。
- **EPS/PDF mode**：`RGB`（默认）、`CMYK`、`Grayscale`。
- **TIF mode**：`RGBlow`（256 色 8 位）、`RGBhi`（24 位）、`CMYK`（默认）、`GRAY`、`MONO`（纯黑白）。
- **TIF 压缩**：`compress`（PackBits）或 `LZW`（Windows）。
- **EPS nofonts**：不嵌入字体，文件更小但要求打开端有同字体。
- `CLEAR`：去掉页面背景色（仅部分格式支持）。

实测（Prism 8.0.2）：

```
ExportTIF "a.tif" 300            → 报错、脚本卡在 ERROR 对话框
ExportTIF "b.tif" 300 RGBhi      → 成功
ExportTIF "c.tif" 300 CMYK LZW   → 成功
ExportPNG "g.png" 300            → 成功
```

> 结论：TIF 至少给到 `<mode>`；中文版对“只给解析度”的写法不容忍。文档说全部可选，与实现不一致。

---

## 6. 结果输出到表格（Table / WTable）

先声明表的目标，再用 `WTable` 写值。

| 命令 | 语法 | 说明 |
|---|---|---|
| `Table Prism` | `Table Prism [datatable number] <CLEAR>` | 写入 Prism 数据表 |
| `Table Text` | `Table Text <&> <'delim'>` | 制表符/自定义分隔文本表（先 `OpenOutput`） |
| `Table CSV` | `Table CSV <'delimiter'>` | CSV 表（先 `OpenOutput`） |
| `Table HTML` | `Table HTML <border #> <width #>` | HTML 表（先 `OpenOutput`） |
| `Table XML` | `Table XML [filename]` | XML 表，必须独立文件 |
| `Table SQL` | `Table SQL [datasource] <table> <login> <password> <CLEAR>` | 写 ODBC 数据库 |
| `WTable` | `WTable [column title] [row] [col] <subcol>` | 从当前结果表取一个格子写入新表 |
| `WTable` | `WTable [column title] [text or %F or %N]` | 直接写文本/变量 |
| `NextRow` | `NextRow` | 手动开始下一行（一般由 `Next` 自动完成） |
| `EndTable` | `EndTable` | 提前结束表 |

官方强调：`WTable` 名字有误导，它只写**一个值**；要整表导出用 `WSheet`/`ExportTable`。
循环体中每个 `Next` 会自动换行，循环结束表也结束。

---

## 7. 写文本文件（W* 系列）

先 `OpenOutput`，再写，最后 `CloseOutput`。

| 命令 | 语法 | 写什么 |
|---|---|---|
| `WTitle` | `WTitle` | 当前 sheet 标题 |
| `WVersion` | `WVersion <;&>` | Prism 版本 |
| `WText` | `WText ["text"] <;&>` | 纯文本 |
| `WDate` | `WDate <;&>` | 日期时间 |
| `WCell` | `WCell [row], [col], <subcol> <;&>` | 单个单元格 |
| `WRow` | `WRow [row], <col>, <subcol> <;&>` | 整行 |
| `WCol` | `WCol [col], <row>, <subcol> <;&>` | 整列（参数表两种写法并存，见官方页面） |
| `WSheet` | `WSheet <row, col, subcol> <;&>` | 整张表 |
| `WTCol` | `WTCol [row, col] <,subcolumn> <;&>` | 转置后写列 |
| `WTRow` | `WTRow [row] <,col, subcol> <;&>` | 转置后写行 |
| `WTSheet` | `WTSheet <row, col, subcol> <;&>` | 转置后写整表 |
| `WBlock` | `WBlock [row(s)] [column(s)] <row label> <;>` | 指定行列块 |
| `WTBlock` | `WTBlock [row(s)] [columns] <row label> <;>` | 同上，转置 |

行尾分隔符语义（官方原文）：

- 行尾 `;` → 下一条 `W` 命令接在同一行，中间加**制表符**。
- 行尾 `&` → 下一条 `W` 命令接在同一行，**不加**制表符。
- 两者都没有 → 换行。

`WBlock` 行列写法（官方表格）：

| 写法 | 含义 |
|---|---|
| `7` / `"7"` | 仅第 7 行/列 |
| `"7-"` | 从 7 开始直到空行/空列 |
| `"7-12"` | 第 7 到 12 行（12 是结束行，不是行数） |
| `"7, 11, 9, 8"` | 指定顺序 |

---

## 8. 循环与模拟

| 命令 | 语法 | 说明 |
|---|---|---|
| `ForEach` | `ForEach [# of loops]` / `ForEach [filespec]` | 固定次数或按文件通配 |
| `ForEachSheet` | `ForEachSheet` | 遍历当前 section 所有 sheet |
| `Next` | `Next` | 结束循环 |
| `Regenerate` | `Regenerate` | 重新生成“Simulate data with random scatter”的数据 |

蒙特卡洛流程（官方）：建含模拟分析的工程 → 循环中 `GoTo` 到生成页 → `Regenerate` → 去结果页取值 → `Next`。

---

## 9. 命令总表（FAQ 1648 原文顺序）

保留原始分类，便于和官方页面逐条对照：

```
Simulations   ForEach [# of loops] · Regenerate · Next · Beep
Loops         ForEach [filespec] · ForEachSheet · Next · Beep
Data tables   SetYReplicates · Copy · Paste · ClearTable · DeleteAllDataSets ·
              DuplicateDataTable · DuplicateFamily · Import · ImportLink ·
              InsertData · InsertDataLink · ExportTable
Graphs        ApplyColorScheme · SetAxisLimits · SetAxisTitle · SetGraphTitle ·
              DuplicateFamily · Print
Export        ExportBMP · ExportEMF · ExportJPG · ExportPCX · ExportPICT(Mac) ·
              ExportPNG · ExportTIF · ExportWMF · ExportPDF · ExportEPS ·
              ExportSVG(9+) · ExportAllPDF · Copy · SendToWord · SendToPP
Tables        Table Prism · Table Text · Table CSV · Table HTML · Table SQL ·
              Table XML · WTable · EndTable · NextRow
Files         SetPath · SetProjectName · Save · Close · Open · OpenOutput ·
              Import
Text          CloseOutput · WTitle · WVersion · WText · WDate · WCell · WCol ·
              WRow · WSheet · WTCol · WTRow · WTSheet · WBlock · WTBlock
General       GoTo · GoTo + · Print · SetSheetTitle · CloseScriptDialog ·
              RecalcAll · SetInfo · SetValueToInfo · SetScriptDialogTitle ·
              CreateLog · Exit
```

`ExportPCX` / `ExportPICT` 只出现在 FAQ 列表，用户指南正文已无说明；PICT 标注为 Mac only。
Prism 8 手册正文列出的导出命令里**没有** `ExportSVG`。
