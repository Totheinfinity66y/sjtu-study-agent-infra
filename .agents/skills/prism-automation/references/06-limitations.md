# 能力边界与版本差异

这份文件回答三个问题：**哪些是 Prism 原生脚本能力，哪些靠模板，哪些根本做不到。**

---

## 1. 能力矩阵

| 任务 | 能否脚本完成 | 说明 |
|---|---|---|
| 打开/关闭/另存工程 | ✅ 原生 | `Open` / `Close` / `Save` |
| 批量导入数据文件 | ✅ 原生 | `Import` + `ForEach` |
| 内嵌数据替换表格 | ✅ 原生 | `InsertData` |
| 清空数据但保留分析链接 | ⚠️ 命令存在但不建议 | `ClearTable` 后本机结果页无法再导出 |
| 触发重算 | ✅ 原生（自动） | 改数据后自动，必要时 `RecalcAll` |
| 导出数据/结果表 | ✅ 原生 | `ExportTable`、`WSheet`、`WBlock` |
| 导出图/布局 | ✅ 原生 | `ExportPNG/TIF/PDF/…` |
| 改图/轴标题、轴范围 | ✅ 原生（有限） | `SetGraphTitle`、`SetAxisTitle`、`SetAxisLimits` |
| 应用配色方案 | ✅ 原生 | `ApplyColorScheme`（方案须事先存在于 Prism） |
| 遍历/打印所有 sheet | ✅ 原生 | `ForEachSheet` |
| 蒙特卡洛重复模拟 | ✅ 原生 | `Regenerate` + `ForEach n` |
| **新建数据表** | ⚠️ 只能复制 | `DuplicateDataTable` / `DuplicateFamily` |
| **新建分析** | ❌ 不能 | 必须来自模板/已有工程 |
| **新建图形** | ❌ 不能 | 必须来自模板/已有工程 |
| 改分析参数（如检验方法、拟合模型） | ❌ 不能 | 只能改模板里的设置 |
| 改多数图形属性（字体、符号、误差条样式） | ❌ 不能 | 模板决定 |
| 读取任意统计量 | ⚠️ 间接 | 只能按固定行列坐标从结果页 `WCell`/`WTable` 取 |
| 变量、算术、条件判断 | ❌ 不能 | 脚本无表达式、无 if、无循环嵌套 |
| 超过 64,000 字符的脚本 | ❌ 不能 | 硬上限 |

### 一句话总结

> **Prism 脚本 = 批处理胶水，不是统计 API。**
> 任何“自动做统计”的实现，本质上都是「模板里已经做好的分析 → 换数据 → 取结果」。
> 不能把模板化自动分析说成完整统计接口。

## 2. 为什么不能靠 `.pzfx` 绕过模板

官方（`althernatives_to_scripting.htm`）：

> The analysis and graphing stuff is all encrypted in a way you can't access.
> But the data and info are in plain text, structured, XML.

实测：下载的公开 `.pzfx`（79 KB，Prism 8.3 保存）里根本没有 `<Analysis>`/`<Graph>` 标签，
只有 `<Table>`、`<Info>`、`<Template>`（空）。所以“拿别人的 pzfx 当模板”不成立。

## 3. 图形界面自动化

Prism 8 的 ribbon 是自绘 MFC，UI Automation 只暴露少数控件，`Alt+` 加速键无效，
无 Invoke 模式，只能按坐标点击（旧会话结论）。本 Skill **不采用 GUI 模拟**，
模板通过「官方模板库」或用户一次性手工创建解决。

## 4. 版本差异（Prism 8 vs 官方最新文档）

| 命令/特性 | Prism 8 手册 | Prism 11 文档 | 本机 8.0.2 实测 |
|---|---|---|---|
| `ExportSVG` | ❌ 不存在 | ✅ | 未测（应不支持） |
| `ExportPDF` / `ExportAllPDF` | ✅ | ✅ | 未测 |
| `SetYReplicates` | ✅ | ✅ | 未测 |
| `GoTo … V<n>` | ✅ | ✅ | ✅ |
| `CreateLayout` | ✅ | ✅ | 未测 |
| `WBlock` / `WTBlock` | ✅ | ✅ | 未测 |
| `ForEachSheet` | ✅ | ✅ | ✅（用于布局刷新） |
| `Exit` | ✅ Windows | ✅ Windows | 未测 |
| `.pzfx` 定义 | 数据+Info | 同 | ✅ 验证无分析/图 |
| `.pzt` 内嵌 blob | 有 | 有 | ✅ 可打开 9.2 模板 |

规则：**新命令一律先按 Prism 8 手册过滤**。官方 FAQ 是最新版本的命令表，包含 8 没有的命令。

## 5. 已知未实测项（标“待核对”）

- `Prism.command` COM 接口（便携版大概率未注册）
- `ExportPDF` / `ExportEPS` / `ExportAllPDF` 在本机的实际输出
- `CreateLayout` 新建布局
- `Table SQL`（需要 ODBC 数据源）
- `SendToWord` / `SendToPP`（需要 Office）
- `/P`、`/L`、`/O`、`/C` 开关
- 中文/英文日志以外的错误消息形态

这些不影响主线（打开模板 → 换数 → 导出 → 保存），属于扩展能力。

## 6. 安全与文件保护

- 脚本的 `Save` 会覆盖同名文件；控制器在调用前检查目标是否存在，默认拒绝覆盖（`--force` 才覆盖）。
- `OpenOutput` 默认**追加**，重复运行会重复写；控制器生成脚本时一律加 `CLEAR`。
- `Exit` 会关闭所有文件且不保存，正常流程不要用；用 `Close` 收尾。
- 出错会留下 `ERROR! STOPPED!` 的 Prism 进程，控制器必须清理。

## 7. 本机怪癖汇总（8.0.2 中文便携版，已复现）

这些不是官方文档的内容，而是本机行为；换机器/版本需要重新验证。

| 怪癖 | 影响 | 规避 |
|---|---|---|
| 参数不加引号即失败 | 所有命令 | 生成脚本时一律加引号 |
| `Open` 绝对路径失败 | 打开模板/工程 | `SetPath` + 相对文件名 |
| `<Data>` 逗号后有空格即失败 | `InsertData` | `1,2,3` 紧凑写法 |
| `ClearTable` 后结果页无法导出 | 批量换数据 | 用 `InsertData` 原位覆盖 |
| `ExportTable` + `ExportTIF` 同脚本不稳定 | 一次跑完全流程 | 拆两阶段 |
| 注释行解析不稳定 | 带注释的脚本 | 生成的 `.pzc` 不写注释 |
| 退出码不可信（0/1/127 都可能出现在失败时） | 自动化判定 | 解析 `.log` + 检查输出 |
| 失败时弹 `ERROR! STOPPED!` 并挂起 | 批处理卡死 | 控制器超时强杀 |

## 8. 已验证的端到端结果

`tests/test_minimal_loop.py`（2026-12-01，Prism 8.0.2）：

```
phase1 2.41s / phase2 2.42s
stats.csv  1136 bytes（31 行，含 Bottom/Top/LogIC50/HillSlope/IC50、SE、95% CI、R²）
fig.tif    141470 bytes（300 dpi，RGBhi + LZW）
result.pzf 142136 bytes
两段日志均为「完成 ！没有错误.」
```

模拟数据拟合出的 LogIC50 与设定值一致（-6.5 / -4.8），说明换数据后分析确实重算了。
