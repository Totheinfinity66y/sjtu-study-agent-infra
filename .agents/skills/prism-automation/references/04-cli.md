# 命令行调用与本机实测行为

来源：`command_line_switches.htm`、`launching_a_prism_script_from_outside_prism_(windows).htm`、
`special_purpose_commands.htm`；其余为本机 Prism 8.0.2.263 实测。

本机路径（Prism 11.1.0，系统安装）：

```
C:\Program Files\GraphPad\Prism\prism.exe
```

> 2026-12-09 更新：已改用 Prism 11。旧的 Prism 8 便携版已不可用（其目录在 12-01 事故中丢失）。
> **未激活时**启动只会弹 `Activate Prism` 对话框，`@script` 不会执行；激活方式为
> Email Sign In（命名用户许可）或 Serial Number（`GPS-` 开头的机器许可）。
> 激活后已在 **11.1.0 英文版**上验证：`@script.pzc`、隐藏桌面、两阶段导出
> （先导表+存盘，再导图）、`ExportSVG`、日志判定均正常（最小闭环测试通过）。
> 下列 8.0.2 的实测结论仍然适用，11 版差异见 §3、§4。

---

## 1. 命令行开关（官方）

| 开关 | 作用 |
|---|---|
| `@[脚本路径]` | 启动并运行指定 `.pzc` |
| `/U` | 关闭启动时的联网检查更新 |
| `/L` | 生成启动日志（Prism 启不来时排错） |
| `/P [文件]` | 静默打印 Prism 文件所有页 |
| `/O [cfg]` | 使用指定的偏好设置文件 |
| `/C` | 退出时不保存偏好设置 |
| `/E` | 强制重新编译内置方程（.PZE 缓存） |

- `/` 与 `-` 等价。
- 路径含空格时整体加引号：

```
"C:\Program Files\GraphPad\Prism8\prism.exe" @"C:\scripts\doit.PZC"
```

## 2. 脚本结束后的 Prism 行为

官方：若脚本关闭了所有打开的 Prism 文件，Prism 在脚本结束后退出；否则保持打开。

实测：脚本以 `Close` 结束、且所有文件都关闭时，进程退出，无残留。
出错时**不会退出**，见下节。

## 3. 错误行为（关键，实测）

Prism 8.0.2 遇到无法识别/执行失败的命令时：

1. 弹出标题为 `ERROR! STOPPED!` 的脚本对话框；
2. 对话框内是脚本编辑器（含「1 步 / 12 步骤 / 运行 / 关闭」按钮）；
3. **进程一直等待用户操作**，从命令行启动也一样；
4. 此时 `prism.exe` 的退出码不可靠（实测见到 `1`、`127`、`0` 都有）。

因此控制器必须：

- 设超时；
- 超时后读取进程窗口标题，若是 `ERROR! STOPPED!` 则判定脚本失败；
- 强制结束该 `prism.exe` 进程，避免影响下一次运行；
- 同时读取 `.log` 作为错误详情。

## 4. 日志（.log）

- 从文件运行脚本时，Prism 在**脚本同目录**生成同名 `.log`（无需 `CreateLog`）。
- 编码：UTF-8（带/不带 BOM 都能读）。
- 中文版内容：

| 情况 | 日志 |
|---|---|
| 成功 | `完成 ！没有错误.` |
| 失败 | `无法识别的命令` / 其他错误描述 + `问题 ！由于错误导致无法完成.` |

英文版（Prism 11.1.0 实测）：

| 情况 | 日志 |
|---|---|
| 成功 | `COMPLETE! No Errors.` |
| 失败 | `PROBLEM! Not completed because of error.` + 具体错误行（如 `SetPath` / `Unknown Command`） |

注意英文成功日志字面含 `Errors`，失败判定**不能**把裸 `error` 当失败标记；
控制器只匹配 `problem!`、`error!`、`errors occurred` 等明确失败短语。

日志第一行有时是脚本路径的尾部残片（如 `un2`），解析时忽略。

## 5. 退出码不可用

实测汇总：

| 场景 | 退出码 |
|---|---|
| 成功 | `0` |
| `BogusCommand`（有错误对话框） | `0` |
| 模板打不开（有错误对话框） | `127` |
| TIF 参数错误（有错误对话框） | `1` |

**判定成功必须同时满足：进程正常退出 + 日志含成功标记。** 只看退出码会漏报。

## 6. 脚本文件编码（实测）

| 编码 | 结果 |
|---|---|
| UTF-8 **带 BOM** + CRLF | ✅ 正常 |
| UTF-8 无 BOM | ❌ 第一条命令被判“无法识别的命令” |
| 注释/命令中中文路径 | ✅（带 BOM 时） |

Python 写法：

```python
with open(path, "w", encoding="utf-8-sig", newline="\r\n") as f:
    f.write(script)
```

## 7. OLE / COM 自动化（官方文档提到，本机待核对）

官方原文示例（VBA）：

```vb
Set Prism = CreateObject("Prism.command")
Prism.SetPath ("C:\data\july99")
Prism.visible
Prism.runcommand ("c:\prism5\doseresp.pzc")
Prism.quit
Set Prism = Nothing
```

- ProgID：`Prism.command`
- 方法：`SetPath`、`RunCommand`、`Visible`、`Quit`
- 官方说优点是调用方会等 Prism 跑完、且可临时改数据目录。

**本机状态：待核对。** 便携版通常不写注册表，`CreateObject` 很可能失败；
本 Skill 默认走 `@script.pzc` 命令行，不依赖 COM。

## 8. Shell/VBA 调用注意（官方）

- 官方说「Prism 从命令行启动时不可见」——**实测不成立**：8.0.2 从命令行启动照样在主桌面建窗口，
  且会抢焦点。要做到真正不可见，见下面的 §11。
- `Shell` 不会等待 Prism 结束，必须在脚本末尾写一个 `done.txt` 之类的完成标记，
  由调用方轮询；本 Skill 的 Python 控制器用 `CreateProcessW` + `WaitForSingleObject`，不需要该技巧。

## 9. 脚本长度与性能

- 上限 64,000 字符。
- 实测：单个模板「打开 → 换数据 → 导结果 → 存盘」约 2.4 秒；
  「打开存盘 → 导图」约 2.4 秒。

## 10. 本机实测出的脚本写法约束（重要）

这些都不是官方文档写的，是 8.0.2 中文便携版跑出来的。违反任意一条，
日志会给出 `无法识别的命令` / `问题 ！由于错误导致无法完成.`，但**不会指出是哪一行**。

| 约束 | 证据 |
|---|---|
| 命令参数**一律加双引号**（路径、文件名），不加引号会失败 | `SetPath D:\...`、`Open template.pzt` 均失败 |
| `Open` 用**绝对路径**会失败 → 先 `SetPath` 到目录，再 `Open "相对名"` | `Open "D:\...\x.pzt"` → 打开失败 |
| 工作目录**不要放 `Documents`、`AppData`、`%TEMP%` 下**（2026-12-08 实测） | 同样的脚本：`SetPath` 到 `C:\Temp\x`、`C:\Users\<me>\x`、`D:\x` → 导图成功；到 `~\Documents\x`、`~\Documents2\x`、`~\AppData\Local\x`、`%TEMP%\x` → `ExportTIF`/`Save` 报 `无法识别的命令`。与 8.3 短名无关（短名目录里 `Open`/`InsertData` 正常）。触发条件**待核对**，稳妥做法是把工作目录放 `D:\` 或 `C:\Temp` |
| 模板/文件先复制到工作目录，避免路径过长与空格 | 官方模板目录名带空格 |
| `<Data>` 行内逗号后**不能有空格** | `1, 2, 3` 失败，`1,2,3` 成功 |
| `ClearTable` 之后**单独**再 `ExportTable` 会报错；`ClearTable` + `InsertData` 重新灌数则正常 | 清空后直接导 R2 必然报错；清空后灌新数据、导图正常 |
| `ExportTable` 与 `ExportTIF` **同一次运行**不稳定 | 拆成两段运行后稳定 |
| `SetAxisTitle X, "标题"`（逗号后有空格）会失败；`X,"标题"` 通过 | 三种写法逐一实测 |
| 命令参数里不能有非 ASCII 字符（如 `±`） | 标题带 `±` 时整脚本被判 `无法识别的命令` |
| 注释行（`//`、`/* */`）解析不稳定，ASCII 注释尤其容易触发失败 | 生成脚本时不写注释 |
| 日志第一行可能是脚本路径尾部残片或 BOM 空行 | 解析时忽略第一行 |

> 任何一条命令非法，日志**只会报脚本第一行**（`SetPath 无法识别的命令`），
> 不要以为真的是 `SetPath` 写错了——先按上表逐条排除。

因此本 Skill 推荐的运行形态是**两阶段**：

```
阶段 1：SetPath → Open 模板 → GoTo D,1 → InsertData → GoTo R,2 → ExportTable → Save → Close
阶段 2：SetPath → Open 存盘 → GoTo G,1 → ExportTIF → Close
```

`tests/test_minimal_loop.py` 就是这个形态的可执行版本。

---

## 11. 静默运行：把 Prism 放到一张隐藏桌面上（实测有效）

Prism 是 GUI 程序，`@script` 也一定会建主窗口。要「不打扰桌面」，用 Windows 的
**桌面隔离**：`CreateDesktopW` 建一张新桌面，`CreateProcessW` 时把
`STARTUPINFO.lpDesktop` 指向它，再 `SW_HIDE`。进程照常跑，窗口全在那张看不见的桌面上，
跑完 `CloseDesktop` 即可。连 Prism 自己的对话框（欢迎页、注册框、`ERROR! STOPPED!`）
也不会上主桌面。

```python
hdesk = user32.CreateDesktopW("PrismHidden", None, None, 0, GENERIC_ALL, None)
si.lpDesktop = "PrismHidden"; si.dwFlags = STARTF_USESHOWWINDOW; si.wShowWindow = SW_HIDE
kernel32.CreateProcessW(exe, cmdline, None, None, False, CREATE_NO_WINDOW,
                        None, None, byref(si), byref(pi))
...
user32.CloseDesktop(hdesk)
```

`PrismController(hidden=True)`（默认）就是这么做的；调试时用 `hidden=False` 或
`prism_controller.py run x.pzc --visible` 才开在用户桌面上。

## 12. 命令行参数**不能带引号**（最容易踩的坑）

Prism 直接解析 `GetCommandLine()`，不做去引号处理：

| 命令行 | 结果 |
|---|---|
| `prism.exe @D:\work\a.pzc` | ✅ 正常执行 |
| `prism.exe "@D:\work\a.pzc"` | ❌ 引号被当成路径的一部分 → 找不到脚本 → **退回欢迎页空转** |

后者的症状极具误导性：进程不退出、**不生成 `.log`**、日志里只有
`Success: InitProgram` 之后每 5 秒一次的 `GC:` 心跳。看到这种日志就查引号。

由此推出路径约束：

- 脚本路径**不能含空格**（不能靠引号补救）→ 工作目录也要挑不含空格的；
- 8.3 短名（`C:\Users\SHORT~1\...`）Prism **不认**，别用短名绕空格；
- 只有 `prism.exe` 自己的路径可以加引号（那是 CreateProcess 的 argv[0]，不是 Prism 解析的部分）。

Python 里正确写法：

```python
cmdline = f'"{exe}" @{script}'          # 只有 exe 加引号
# 不要用 subprocess([exe, "@" + script])：路径含空格时 list2cmdline 会自动加引号
```

## 13. Prism 9 的激活墙

从 `InstallPrism9.msi` 用 `msiexec /a` 解包出来的 prism.exe 可以启动，但会弹
`PrismActivationDlg`（标题 `Register Prism`），只给三个出口：

- 输入序列号（安装包里的 `key.txt` 只是通用说明，**没有序列号**）；
- `Cancel` → 退出；
- `Use Prism in viewer mode` → 进入只读查看模式，**不执行 `@script`**。

所以本 Skill 固定在已注册的 Prism 8 上；解包 Prism 9 只为取它的模板库（见 05）。

