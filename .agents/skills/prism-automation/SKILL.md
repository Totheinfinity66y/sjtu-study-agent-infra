---
name: prism-automation
description: 用官方 CLI 驱动本机 GraphPad Prism 8，批量把数据灌进官方/自制模板、算子、导出统计表与出版级图片。适用于“用 Prism 自动出图/出统计结果”“批量处理多个数据文件”这类科研任务。
---

# GraphPad Prism 自动化

用 `prism.exe @script.pzc` 无界面运行 Prism，完成「模板 → 换数据 → 重算 → 导统计 → 导图 → 存工程」。
**Prism 脚本不能新建分析或图形**，所有统计与图样式必须来自模板。

Prism 是 GUI 程序，启动必建窗口。控制器默认把进程放到一张**隐藏桌面**上跑，
用户桌面全程没有窗口、弹窗或任务栏项（实现见 `scripts/prism_controller.py`）。

## 什么时候用

- 已有（或准备用）一个 Prism 模板，需要按批换数据、批量导出；
- 需要 Prism 的拟合/检验结果，且要求结果可复现、可在 Prism 里继续手工编辑；
- 不想手点 GUI。

不适合：需要临时新建一种分析/图（脚本做不到，先在 Prism 里建模板）；
需要任意统计 API（Prism 没有，考虑 R/Python）。

## 前置检查（每次开工先做）

1. Prism 可执行文件存在（默认安装路径示例）：
   `C:\Program Files\GraphPad\Prism\prism.exe`
   **必须先激活**：未激活时启动只会弹 `Activate Prism` 对话框，脚本不会执行。
2. 官方模板库已解包（67 个 `.pzt`）：

   ```
   python scripts/fetch_official_templates.py --msi "<InstallPrism9.msi 路径>"
   python scripts/fetch_official_templates.py --list
   ```

3. 自检：

   ```
   python scripts/prism_controller.py doctor
   ```

找不到 Prism 时，设置环境变量 `PRISM_EXE`，或在 skill 目录写 `prism.local.json`：
`{"prism_exe": "D:\\...\\prism.exe"}`（该文件已被 gitignore）。

## 标准流程（两阶段）

```
阶段 1  打开模板 → GoTo D,1 → InsertData 覆盖数据 → GoTo R,2 → ExportTable → Save → Close
阶段 2  打开存盘 → GoTo G,1 → ExportTIF/ExportPNG → Close
```

为什么要拆两段：本机 8.0.2 里 `ExportTable` 和 `ExportTIF` 放在同一脚本会随机失败（实测）。

```python
import sys; sys.path.insert(0, r"<skill>\\scripts")
from prism_controller import PrismController
from pzc_builder import Pzc

ctl = PrismController(timeout=90)
script = (Pzc()
          .set_path(workdir)
          .open("template.pzt")
          .goto("D", 1)
          .insert_data(rows)          # rows: 每行 [X, Y1a, Y1b, Y1c, Y2a, ...]
          .goto("R", 2)               # R2 = 统计结果页；R1 通常只是数据视图
          .export_table("stats.csv")
          .save("result.pzf")
          .close())
res = ctl.run_text(script.render(), workdir, name="phase1",
                   expect=[workdir + "\\stats.csv", workdir + "\\result.pzf"])
res.require_ok()
```

结果可信的判定：`ok=True`（正常退出 **且** 日志无失败标记 **且** 声明的输出存在且非空）。
**退出码不可信**：失败时可能是 0 / 1 / 127。

## 写脚本的硬规则（实测，违反就不报具体行号地失败）

1. `.pzc` 必须 **UTF-8 带 BOM + CRLF**（`Pzc.write` / 控制器已处理）。
2. 脚本**内容**里参数一律加双引号；但**命令行**上的 `@脚本` 参数**绝对不能带引号**，
   路径也不能含空格——Prism 会退回欢迎页空转（症状：没有 `.log`、进程挂住）。
3. `Open` 只用**相对文件名**；先 `SetPath` 到工作目录，模板先复制进去。
   工作目录不要用 8.3 短名（含 `~`，如 `SHORT~1`），用 `long_path()` 展开；
   也不要放在 `Documents`、`AppData`、`%TEMP%` 下——实测这些位置 `ExportTIF`/`Save`
   会报 `无法识别的命令`（原因待核对），放 `D:\` 或 `C:\Temp` 下正常。
4. `<Data>` 行内逗号后**不能有空格**：`1,2,3`，不是 `1, 2, 3`。
5. **换数据用 `InsertData` 原位覆盖**；行数与模板不一致时先 `ClearTable 1, 1` 再 `InsertData`
   （否则会留旧数据）。**不要写不带参数的 `ClearTable`**：实测它会把列标题（组名）一起擦掉，
   图上的 X 轴组标签和结果表表头都会消失。`ClearTable` 之后不要直接 `ExportTable` 导结果页。
6. **不要在同一脚本里同时 `ExportTable` 和 `ExportTIF`**：拆两阶段。
7. 生成脚本**不写注释**；脚本里不要出现非 ASCII 字符（`±` 会让整段脚本失败）。
8. 单脚本 ≤ 64,000 字符；循环不能嵌套。
9. 官方模板要用 **Prism 9.2 及更早**的版本生成的；9.5 的文件 Prism 8 只读，改一个字节就打不开。

## 模板怎么来

- 官方模板库：`templates/official/`（67 个，来自 GraphPad Prism 9 安装包，Prism 8 实测可打开）。
  常用清单见 [references/05-templates.md](references/05-templates.md) 与 `templates/catalog.json`。
- 自制模板：在 Prism 里建好数据表 + 分析 + 图，`File > Save Special > Save Template`。
- 选型先看分析类型和**数据形状**（组数、重复数、行数），脚本只能换数值，不能改结构。

## 能力边界（一句话版）

| 能做 | 只能靠模板 | 做不到 |
|---|---|---|
| 打开/保存/关闭、导入、导出、导航、循环、打印 | 分析类型与参数、图样式、配色方案的存在性 | 新建分析/图形、改统计方法、任意算术/条件判断 |
| 导任意结果表/图、改标题与轴范围 | 结果的“位置”（R 页与 V 标签）由模板决定 | 把 Prism 当统计 API 调用 |

选错模板时不会得到“另一种统计”，只会得到模板里那一种统计的输出。

## 参考资料（按需读取，不要一次全读）

| 文件 | 何时读 |
|---|---|
| [references/00-sources.md](references/00-sources.md) | 要溯源、核对官方 URL 与版本 |
| [references/01-syntax.md](references/01-syntax.md) | 写脚本、查行列编号、循环变量 |
| [references/02-commands.md](references/02-commands.md) | 查某条命令的完整语法与参数 |
| [references/03-import-export.md](references/03-import-export.md) | 导入数据、导出结果/图像/文本 |
| [references/04-cli.md](references/04-cli.md) | 命令行开关、日志、错误、实测约束 |
| [references/05-templates.md](references/05-templates.md) | 选模板、建模板、官方模板清单 |
| [references/06-limitations.md](references/06-limitations.md) | 能力边界、版本差异、未实测项 |

## 目录

```
SKILL.md              本文件
references/           官方文档整理 + 实测约束
scripts/
  prism_controller.py 找 Prism、跑脚本、超时/错误处理、日志与输出校验
  pzc_builder.py      生成合法 .pzc 的 DSL（自动加引号、校验参数）
  fetch_official_templates.py  从官方安装包解出模板库并生成 catalog
templates/
  official/           官方 .pzt（gitignore，按需解包）
  catalog.json        模板清单
  README.md           模板获取与选型
examples/             可运行示例
tests/
  test_minimal_loop.py 端到端闭环测试
```

## 排错

| 现象 | 处理 |
|---|---|
| 没有 `.log`、进程挂住、日志只有 `Success: InitProgram` + 每 5 秒 `GC:` | **命令行 `@脚本` 被加了引号**，或路径含空格/8.3 短名 → 退回欢迎页空转 |
| 日志 `无法识别的命令` | 先查 BOM、`<Data>` 空格、注释、非 ASCII 字符；**日志只报第一行，不代表真是那一行错** |
| 日志 `问题 ！由于错误导致无法完成.` | 多半是结果页/图不存在，或 `ClearTable` 后直接 `ExportTable` |
| 进程不退出、窗口标题 `ERROR! STOPPED!` | 控制器会超时强杀；看 `.log` 定位 |
| 打开模板报“打开失败” | 模板可能是 Prism 9.5 及以后生成的（版本墙），换 9.2 的 |
| 导出图里有方块/缺字 | 标题里用了中文或 Unicode 下标，改回 ASCII |
| 导出文件缺失 | `run_script(expect=[...])` 会报出来；检查 `SetPath` 与相对名 |
| 结果页导出的是数据 | `R1` 是数据视图，统计在 `R2`（模板而定） |
| 拟合没更新 | 确认是 `InsertData` 覆盖且行列形状与模板一致 |
